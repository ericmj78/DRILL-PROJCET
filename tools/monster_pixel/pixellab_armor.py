"""PixelLab API로 던전의 기사 몬스터(마법 갑옷) 도트 시트를 만든다. 방법은 거미·잔향 기사와 같다.

줄: 걷기 8, 공격(검 내려베기) 8, 대기 4, 방어(검을 가로로 들어 막기) 8.
원본: 기존 일러스트 걷기 시트(monster_concepts/magic-armor-walk.png)의 첫 칸 = armor_source.png (왼쪽을 봄)
사용: python tools/monster_pixel/pixellab_armor.py [원본 일러스트.png]
  원본을 주면 기본 도트(armor_base.png)부터 새로 만들고, 없으면 있는 기본 도트로 동작만 만든다.
결과: assets/PixelLab/몬스터/armor.png, armor_echo.png (한 칸 176 × 136, 왼쪽을 봄)
필요: 환경변수 PIXELLAB_TOKEN
"""
import sys

from PIL import Image

from pixellab_spider import OUT, animate_pm, build_sheet, echo, make_base

SIZE, LEFT, FEET, WIDTH = (176, 136), 50, 130, 75   # 화면 키 약 120 (stages.py magic_armor size 115). 검이 앞(왼쪽) 아래로 뻗어 있다
LOOK = ('haunted suit of dark steel plate armor knight with a purple plume, glowing blue eye slit, '
        'purple tabard, holding a longsword, crisp dark outline, side view game sprite')
SUBJECT = {'subject_description': 'an empty haunted suit of dark steel plate armor with a purple plume on the helmet, '
                                  'a glowing blue eye slit, a purple tabard and a longsword',
           'initial_pose': 'standing upright holding the longsword low in front', 'direction': 'west', 'view': 'side'}
ROWS = (                   # 줄 순서는 monster_sprite.py(ARMOR)와 같다 / (이름, 칸 수, 시드, 동작)
    ('walk', 8, 1, 'walks forward to the left with heavy clanking armored steps in a looping walk cycle, the armored legs '
                   'stride one after the other, the body rises and dips, the plume and tabard sway'),
    ('attack', 8, 1, 'raises the longsword high over the helmet and slashes it down hard in front, then returns to the stance'),
    ('idle', 4, 1, 'stands guard breathing slowly in place, the plume and tabard drift gently, the eye slit glows'),
    ('guard', 8, 2, 'braces into a defensive stance and raises the longsword crosswise in front of the helmet to block, '
                    'holds the block firmly, then lowers the sword back to the stance'),
)
PUSH = (0, 2, 3, 3, -8, -12, -8, -3)   # 공격 줄 칸마다 몸을 옮기는 양 (+ 뒤, - 앞=왼쪽)

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    base_path = OUT / 'armor_base.png'
    if len(sys.argv) > 1:
        make_base(sys.argv[1], LOOK, WIDTH, SIZE, LEFT, FEET).save(base_path)
        print('base saved')
    base = Image.open(base_path).convert('RGBA')
    rows = {name: animate_pm(base, count, seed, action, SUBJECT) for name, count, seed, action in ROWS}
    sheet = build_sheet(base, rows, ROWS, PUSH)
    sheet.save(OUT / 'armor.png')
    echo(sheet).save(OUT / 'armor_echo.png')
