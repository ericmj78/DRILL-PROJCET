"""보스전 pixelfx 시트의 흰 섬광을 누그러뜨린다 (보스 맵에서 하얗게 번쩍이지 않게).

거의 흰 픽셀(가장 어두운 채널이 190 넘음)을 그 시트의 본래 색(채도 있는 밝은 픽셀의 평균)으로 물들이고 반투명하게 한다.
모양과 움직임은 그대로다. 한 번 돌린 시트에 다시 돌려도 흰 픽셀이 없어 바뀌지 않는다.
사용: python tools/stage_art/tone_down_flash.py
"""
import colorsys
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from asset_paths import asset_path  # noqa: E402

SHEETS = ('magic-circle', 'blink-in', 'blink-out', 'chain-spikes', 'holy-pillar', 'dark-explosion', 'mana-burst',
          'spell-charge', 'ground-slam', 'crit-hit', 'black-hole', 'rune-circle', 'dirt-explosion', 'heavy-landing',
          'arcane-beam', 'resurrection', 'lightning-strike', 'flying-skull', 'wisp', 'zap-hit', 'arcane-orb',
          'feather-burst')   # 2단 점프 깃털도 보스방에서 하얗게 터진다
# 보스 PixelLab 시트: 흰 픽셀이 FLASH_FRAME개 넘는 장면(베기 궤적·낙뢰 섬광)만 누그러뜨린다. 평소 장면의 하이라이트는 둔다.
# 값: (칸 폭, 칸 높이, 물들일 색 또는 None = 그 장면의 본래 색). 주인공의 대시·2단 점프 폭발과 베기 궤적은 연한 하늘색으로.
HERO_TINT = (170, 196, 236)
SPRITES = {'PixelLab/몬스터/grand_witch.png': (256, 176, None), 'PixelLab/몬스터/grand_witch_broom.png': (256, 176, None),
           **{f'PixelLab/주인공/hero_{name}_{kind}.png': (width, 160, HERO_TINT)
              for name, width in (('dash', 224), ('double_jump', 160), ('attack', 160)) for kind in ('sheet', 'echo')}}
FLASH_FRAME = 200
# 능력 획득 알림판(pixelfx ui/achievement): 메달이 하얗게 터지는 장면에서 메달 쪽(x < MEDAL_RIGHT)만 금빛으로. 글자는 둔다.
CARDS = ('skill-unlock', 'skill-unlock-spin', 'skill-unlock-wave')
MEDAL_RIGHT, MEDAL_FLASH, MEDAL_TINT = 76, 400, (255, 214, 120)
WHITE_FROM = 190


def accent(image):
    """채도 있는 밝은 픽셀 중 가장 밝은 4분의 1의 평균색. 없으면 옅은 회색."""
    lit = []
    for r, g, b, a in image.get_flattened_data():
        if a > 150:
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if s > 0.3 and v > 0.45:
                lit.append((v, r, g, b))
    if not lit:
        return 180, 176, 190
    lit.sort(reverse=True)
    top = lit[:max(1, len(lit) // 4)]
    return tuple(round(sum(p[i] for p in top) / len(top)) for i in (1, 2, 3))


def tone(path):
    image = Image.open(path).convert('RGBA')
    tone_image(image)
    image.save(path)


def tone_frames(path, w, h, tint=None):
    image = Image.open(path).convert('RGBA')
    for top in range(0, image.height, h):
        for left in range(0, image.width, w):
            frame = image.crop((left, top, left + w, top + h))
            if sum(1 for p in frame.get_flattened_data() if p[3] > 150 and min(p[:3]) > 215) > FLASH_FRAME:
                tone_image(frame, tint)
                image.paste(frame, (left, top))
    image.save(path)


def tone_card(name):
    meta = json.loads((asset_path(f'attack_fx/{name}.json')).read_text(encoding='utf-8'))['meta']['pixelfx']
    path = asset_path(f'attack_fx/{name}.png')
    image = Image.open(path).convert('RGBA')
    (w, h), cols = meta['frameSize'], meta['columns']
    for f in range(meta['frames']):
        left, top = f % cols * w, f // cols * h
        frame = image.crop((left, top, left + w, top + h))
        if sum(1 for p in frame.get_flattened_data() if p[3] > 150 and min(p[:3]) > 215) > MEDAL_FLASH:
            medal = frame.crop((0, 0, MEDAL_RIGHT, h))
            tone_image(medal, MEDAL_TINT)
            image.paste(medal, (left, top))
    image.save(path)


def tone_image(image, tint=None):
    tint = tint or tuple(round(c * 0.8 + 255 * 0.2) for c in accent(image))
    px = image.load()
    for y in range(image.height):
        for x in range(image.width):
            r, g, b, a = px[x, y]
            low = min(r, g, b)
            if a and low > WHITE_FROM:
                t = (low - WHITE_FROM) / (255 - WHITE_FROM)
                px[x, y] = (*(round(c + (k - c) * t) for c, k in zip((r, g, b), tint)), round(a * (1 - 0.45 * t)))


if __name__ == '__main__':
    for name in SHEETS:
        tone(asset_path(f'attack_fx/{name}.png'))
        print('toned', name)
    for name, (w, h, tint) in SPRITES.items():
        tone_frames(asset_path(name), w, h, tint)
        print('toned flash frames in', name)
    for name in CARDS:
        tone_card(name)
        print('toned medal flash in', name)
