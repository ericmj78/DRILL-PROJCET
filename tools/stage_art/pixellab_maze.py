"""3스테이지 포털 방 미로판 3장. 돌판은 PixelLab, 빛나는 관(길)은 실제 판정 미로(maze_puzzle.py)에서 그린다.

1) create-image-pixflux: 참고 그림(assets/미로/16·17·18)의 돌판을 테두리만 남겨 줄인 것을 init 그림으로,
   같은 느낌의 도트 돌판을 만든다 → assets/미로/도트/돌판_N.png (있으면 다시 만들지 않는다)
2) 돌판 위에 미로의 벽(연결되지 않은 칸 사이)마다 빛나는 관을 그린다. 열쇠는 관 사이 칸으로 다녀 판정과 1:1로 맞는다.
   가운데(열쇠 시작 칸) 금빛, 왼쪽 출구 초승달 빛도 같이 그린다 → assets/미로/포털미로_N.png
사용: python tools/stage_art/pixellab_maze.py   (필요: 환경변수 PIXELLAB_TOKEN, 돌판이 없을 때만)
그림 1칸 = 맵 4. 미로판(맵 1200 × 560)은 그림의 (MX, MT)부터 300 × 140칸, 바깥 테두리를 더해 324 × 152칸.
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageStat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent / 'monster_pixel'))
from maze_puzzle import MAZE_HEIGHT, MAZE_WIDTH, KeyMaze  # noqa: E402

DIR = ROOT / 'assets' / '미로'
SCALE = 4                                   # 그림 1칸 = 맵 4
MX, MT, MB = 12, 6, 6                       # 미로판 바깥 여백 (좌우, 위, 아래). view가 같은 값으로 그린다 (PixelLab은 4의 배수 크기만 받는다)
W, H = MAZE_WIDTH // SCALE + 2 * MX, MAZE_HEIGHT // SCALE + MT + MB
FRAME = (14, 9, 8)                          # 돌 테두리 두께 (좌우, 위, 아래). 미로판 가장자리 반 칸 안쪽까지만 덮는다
LOOK = ('a carved ancient stone tablet frame seen from the front, lavender grey stone blocks with moss and small vines, '
        'flat dark cracked stone slab in the middle with nothing on it, crisp pixel art, dark fantasy dungeon')
# 참고 그림, 그 안의 돌판 테두리 바깥 사각형, 테두리 두께(좌, 위, 우, 아래), 관 색(외곽선, 몸, 밝은 줄, 빛)
PANELS = {
    1: ('16_달장식_돌미로.png', (445, 260, 1300, 707), (55, 42, 55, 40),
        ((28, 26, 60), (128, 132, 214), (206, 210, 255), (96, 104, 255))),
    2: ('17_마법_석판.png', (455, 255, 1290, 710), (42, 45, 42, 45),
        ((40, 22, 70), (172, 136, 240), (240, 226, 255), (166, 96, 255))),
    3: ('18_푸른_유리미로.png', (435, 265, 1300, 715), (40, 30, 40, 28),
        ((16, 34, 48), (104, 176, 196), (204, 246, 255), (64, 216, 255))),
}
GOLD = (232, 178, 76)


def nine_slice(src, border, size, target):
    """테두리 두께는 target으로, 가운데는 size에 맞게 늘린다."""
    l, t, r, b = border
    tl, tt, tb = target
    sw, sh = src.size
    w, h = size
    xs, txs = (0, l, sw - r, sw), (0, tl, w - tl, w)
    ys, tys = (0, t, sh - b, sh), (0, tt, h - tb, h)
    out = Image.new('RGBA', size)
    for i in range(3):
        for j in range(3):
            piece = src.crop((xs[i], ys[j], xs[i + 1], ys[j + 1]))
            out.paste(piece.resize((txs[i + 1] - txs[i], tys[j + 1] - tys[j]), Image.LANCZOS), (txs[i], tys[j]))
    return out


def make_panel(number):
    from pixellab_spider import b64, call, unb64
    name, rect, border, _ = PANELS[number]
    src = Image.open(DIR / name).convert('RGBA').crop(rect)
    l, t, r, b = border
    # 참고 그림의 관과 열쇠는 지우고 안쪽을 돌 색 한 가지로 칠한다 (돌 무늬는 draw_stones가 깐다)
    inner = src.crop((l, t, src.width - r, src.height - b))
    color = tuple(int(v) for v in ImageStat.Stat(inner.convert('RGB')).median)
    src.paste(Image.new('RGBA', inner.size, (*color, 255)), (l, t))
    init = nine_slice(src, border, (W * 4, H * 4), tuple(v * 4 for v in FRAME)).resize((W, H), Image.LANCZOS)
    # 세기 300: 500이면 init을 거의 그대로 따라 흐릿했다
    return unb64(call('POST', '/create-image-pixflux', {
        'description': LOOK, 'image_size': {'width': W, 'height': H}, 'view': 'side',
        'init_image': b64(init), 'init_image_strength': 300, 'seed': number})['image'])


def draw_stones(panel, number):
    """돌판 안쪽에 어두운 돌 블록 무늬를 깐다. 관보다 눈에 덜 띄게 명암 차이를 작게 한다."""
    rng = random.Random(number)
    left, top, right, bottom = FRAME[0], FRAME[1], W - FRAME[0], H - FRAME[2]
    base = panel.getpixel((W // 2, H // 2))[:3]

    def shade(k):
        return tuple(max(0, min(255, v + k)) for v in base)
    d = ImageDraw.Draw(panel)
    y = top
    while y < bottom:
        height = rng.randint(6, 9)
        x = left - rng.randint(0, 12)
        while x < right:
            width = rng.randint(10, 20)
            x1, y1 = max(x, left), min(y + height, bottom) - 1
            x2 = min(x + width, right) - 1
            if x2 > x1:
                d.rectangle((x1, y, x2, y1), fill=shade(rng.randint(-6, 6)))
                d.line((x1, y, x2, y), fill=shade(-16))       # 위쪽 이음매
                d.line((x1, y, x1, y1), fill=shade(-16))      # 왼쪽 이음매
                if rng.random() < .5:
                    d.line((x1 + 1, y + 1, x2 - 1, y + 1), fill=shade(7))
                if rng.random() < .15:                        # 금
                    cx, cy = rng.randint(x1 + 2, max(x1 + 2, x2 - 2)), y + 2
                    for _ in range(rng.randint(2, 4)):
                        d.point((cx, cy), fill=shade(-20))
                        cx, cy = cx + rng.choice((-1, 1)), cy + 1
            x += width
        y += height


def cell_center(maze, cell):
    return (round(MX + (cell[0] + .5) * MAZE_WIDTH / SCALE / maze.width),
            round(MT + (maze.height - 1 - cell[1] + .5) * MAZE_HEIGHT / SCALE / maze.height))


def draw_pipes(panel, maze, colors):
    outline, body, shine, glow = colors
    # 관 = 벽. 열쇠는 관 사이의 칸으로 다닌다. 연결되지 않은 이웃 칸 사이와 바깥 테두리(출구 칸 왼쪽 빼고)에 관을 놓는다
    corner = lambda i, j: (round(MX + i * MAZE_WIDTH / SCALE / maze.width),
                           round(MT + (maze.height - j) * MAZE_HEIGHT / SCALE / maze.height))
    walls = []
    for (x, y), links in maze.links.items():
        if (x + 1, y) not in links:
            walls.append(((x + 1, y), (x + 1, y + 1)))
        if (x, y + 1) not in links:
            walls.append(((x, y + 1), (x + 1, y + 1)))
        if y == 0:
            walls.append(((x, 0), (x + 1, 0)))
        if x == 0 and (x, y) != maze.exit:
            walls.append(((0, y), (0, y + 1)))
    segments = [(corner(*a), corner(*b)) for a, b in walls]
    # 관 굵기: 칸이 넉넉하면 7칸, 좁은 3번 미로는 5칸
    grow = 3 if min(MAZE_WIDTH / maze.width, MAZE_HEIGHT / maze.height) / SCALE >= 12 else 2
    nodes = {p for segment in segments for p in segment}
    shadow = Image.new('RGBA', panel.size)   # 관이 돌판 위로 솟아 보이게 오른쪽 아래로 그림자
    sd = ImageDraw.Draw(shadow)
    for (x1, y1), (x2, y2) in segments:
        sd.rectangle((min(x1, x2) - grow + 1, min(y1, y2) - grow + 2,
                      max(x1, x2) + grow + 1, max(y1, y2) + grow + 2), fill=(6, 4, 14, 120))
    panel.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(0.6)))
    halo = Image.new('RGBA', panel.size)
    hd = ImageDraw.Draw(halo)
    for (x1, y1), (x2, y2) in segments:
        hd.rectangle((min(x1, x2) - grow - 2, min(y1, y2) - grow - 2,
                      max(x1, x2) + grow + 2, max(y1, y2) + grow + 2), fill=(*glow, 80))
    panel.alpha_composite(halo.filter(ImageFilter.GaussianBlur(1.5)))
    d = ImageDraw.Draw(panel)
    for g, color in ((grow, outline), (grow - 1, body)):
        for (x1, y1), (x2, y2) in segments:   # 마디는 원으로 그려 꺾이는 곳 바깥 모서리가 둥글다
            if x1 == x2:
                d.rectangle((x1 - g, min(y1, y2), x1 + g, max(y1, y2)), fill=color)
            else:
                d.rectangle((min(x1, x2), y1 - g, max(x1, x2), y1 + g), fill=color)
        for x, y in nodes:
            d.ellipse((x - g, y - g, x + g, y + g), fill=color)
    for (x1, y1), (x2, y2) in segments:   # 관 윗줄/왼줄의 빛 반사
        if y1 == y2:
            d.line((min(x1, x2), y1 - 1, max(x1, x2), y1 - 1), fill=shine)
        else:
            d.line((x1 - 1, min(y1, y2), x1 - 1, max(y1, y2)), fill=shine)
    ends = [p for segment in segments for p in segment]
    for x, y in {p for p in ends if ends.count(p) == 1}:   # 혼자 끝나는 관 끝의 둥근 마개
        d.ellipse((x - grow + 1, y - grow + 1, x + grow - 1, y + grow - 1), fill=shine)
    return segments, grow


# 바닥 칸에 새긴 작은 룬 (5 × 5). '#'만 어둡게 판다
RUNES = (
    ('..#..', '.#.#.', '#...#', '.#.#.', '..#..'),
    ('.###.', '#.#.#', '#####', '#.#.#', '.###.'),
    ('.##..', '#....', '#....', '#....', '.##..'),
    ('#.#.#', '#.#.#', '.###.', '..#..', '..#..'),
    ('..#..', '#.#.#', '.###.', '#.#.#', '..#..'),
)
MOSS = ((58, 82, 38), (96, 124, 52), (138, 164, 70))
BRASS = ((112, 74, 34), (200, 146, 62), (255, 222, 140))


def draw_floor_details(panel, maze, number, colors):
    """돌판 안쪽 가장자리를 어둡게 하고, 몇몇 칸 바닥에 룬을 새긴다 (몇 개는 관 색으로 희미하게 빛난다)."""
    rng = random.Random(number * 7)
    left, top, right, bottom = FRAME[0], FRAME[1], W - FRAME[0], H - FRAME[2]
    shade = Image.new('RGBA', panel.size)
    sd = ImageDraw.Draw(shade)
    for k in range(6):
        sd.rectangle((left + k, top + k, right - 1 - k, bottom - 1 - k), outline=(4, 2, 12, 12 * (6 - k)))
    panel.alpha_composite(shade)
    px = panel.load()
    cells = [c for c in maze.links if c not in (maze.start, maze.exit)]
    for cell in rng.sample(cells, len(cells) // 7):
        cx, cy = cell_center(maze, cell)
        rune = rng.choice(RUNES)
        lit = rng.random() < .25
        for j, row in enumerate(rune):
            for i, char in enumerate(row):
                if char == '#':
                    x, y = cx - 2 + i, cy - 2 + j
                    r, g, b, a = px[x, y]
                    if lit:
                        glow = colors[3]
                        px[x, y] = (round(r * .6 + glow[0] * .4), round(g * .6 + glow[1] * .4), round(b * .6 + glow[2] * .4), a)
                    else:
                        px[x, y] = (round(r * .72), round(g * .72), round(b * .72), a)


def draw_wall_details(panel, segments, grow, number):
    """관이 세 갈래 이상 만나는 마디에 놋쇠 징, 몇몇 가로 관 위에 이끼와 아래로 늘어진 덩굴."""
    rng = random.Random(number * 13)
    d = ImageDraw.Draw(panel)
    ends = [p for segment in segments for p in segment]
    for x, y in sorted({p for p in ends if ends.count(p) >= 3}):
        d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=BRASS[0])
        d.point((x, y), fill=BRASS[1])
        d.point((x - 1, y - 1), fill=BRASS[2])
    flat = [seg for seg in segments if seg[0][1] == seg[1][1] and abs(seg[0][0] - seg[1][0]) > 8]
    for (x1, y), (x2, _) in rng.sample(flat, max(3, len(flat) // 9)):
        x = rng.randint(min(x1, x2) + 2, max(x1, x2) - 2)
        for i in range(-2, 3):   # 관 위에 얹힌 이끼 덩이
            if rng.random() < .85:
                d.point((x + i, y - grow - (0 if abs(i) == 2 else 1)), fill=MOSS[2 if i < 0 else 1])
                d.point((x + i, y - grow + 1), fill=MOSS[0])
        if rng.random() < .6:     # 관 아래로 늘어진 덩굴 한 줄기
            for k in range(1, rng.randint(3, 5)):
                d.point((x + (k // 3), y + grow + k - 1), fill=MOSS[1 if k % 2 else 0])


def draw_ring(panel, maze):
    """열쇠가 처음 놓인 칸 바닥에 금빛을 은은하게 비춘다 (칸 안에만, 벽을 덮지 않게)."""
    x, y = cell_center(maze, maze.start)
    r = round(min(MAZE_WIDTH / maze.width, MAZE_HEIGHT / maze.height) / SCALE / 2) - 3
    halo = Image.new('RGBA', panel.size)
    ImageDraw.Draw(halo).ellipse((x - r, y - r, x + r, y + r), fill=(*GOLD, 90))
    panel.alpha_composite(halo.filter(ImageFilter.GaussianBlur(1)))


def draw_exit(panel, maze, colors):
    _, body, shine, glow = colors
    _, y = cell_center(maze, maze.exit)
    halo = Image.new('RGBA', panel.size)
    ImageDraw.Draw(halo).ellipse((-2, y - 9, 14, y + 9), fill=(*glow, 150))
    panel.alpha_composite(halo.filter(ImageFilter.GaussianBlur(2)))
    d = ImageDraw.Draw(panel)
    d.ellipse((1, y - 6, 11, y + 6), fill=(20, 18, 36))
    d.ellipse((2, y - 5, 10, y + 5), fill=shine)
    d.ellipse((4, y - 4, 11, y + 4), fill=body)   # 초승달: 밝은 원을 몸 색 원이 오른쪽에서 가린다
    d.ellipse((5, y - 3, 11, y + 3), fill=(20, 18, 36))


def main():
    (DIR / '도트').mkdir(exist_ok=True)
    for number in PANELS:
        path = DIR / '도트' / f'돌판_{number}.png'
        if not path.exists():
            make_panel(number).save(path)
        panel = Image.open(path).convert('RGBA')
        assert panel.size == (W, H), panel.size
        maze = KeyMaze(number - 1)
        colors = PANELS[number][3]
        draw_stones(panel, number)
        draw_floor_details(panel, maze, number, colors)
        draw_ring(panel, maze)
        draw_exit(panel, maze, colors)
        draw_wall_details(panel, *draw_pipes(panel, maze, colors), number)
        panel.save(DIR / f'포털미로_{number}.png')
        print(number, panel.size)


if __name__ == '__main__':
    main()
