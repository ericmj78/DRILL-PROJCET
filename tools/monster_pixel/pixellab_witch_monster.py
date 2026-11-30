"""PixelLab API로 일반 몬스터 마녀(보스 대마녀 말고) 도트 시트를 만든다. 방법은 거미·마법 갑옷과 같다.

줄: 걷기 8, 공격(지팡이 끝에 마력을 모아 쏘기) 8, 대기 4. 마법탄 이펙트는 게임에서 pixelfx magic-missile로 따로 그린다.
원본: monster_concepts/witch.png를 좌우로 뒤집은 witch_source.png (왼쪽을 봄)
사용: python tools/monster_pixel/pixellab_witch_monster.py [원본 일러스트.png]
  원본을 주면 기본 도트(witch_base.png)부터 새로 만들고, 없으면 있는 기본 도트로 동작만 만든다.
결과: assets/PixelLab/몬스터/witch.png, witch_echo.png (한 칸 176 × 136, 왼쪽을 봄)
필요: 환경변수 PIXELLAB_TOKEN
"""
import sys

from PIL import Image

from pixellab_spider import OUT, animate_pm, build_sheet, echo, make_base

SIZE, LEFT, FEET, WIDTH = (176, 136), 56, 130, 64   # 화면 키 약 118 (stages.py witch size 112). 지팡이가 앞(왼쪽)에 있다
LOOK = ('young witch with a wide purple pointed hat, long wavy dark purple hair, purple cloak and dress with gold trim, '
        'brown boots, holding a tall wooden staff with a glowing teal crystal, crisp dark outline, side view game sprite')
SUBJECT = {'subject_description': 'a young witch with a wide purple pointed hat, long wavy purple hair, a purple cloak '
                                  'and a tall wooden staff topped with a glowing teal crystal',
           'initial_pose': 'standing upright holding the tall staff in front', 'direction': 'west', 'view': 'side'}
ROWS = (                   # 줄 순서는 monster_sprite.py(WALKERS)와 같다 / (이름, 칸 수, 시드, 동작)
    ('walk', 8, 1, 'walks forward to the left in a looping walk cycle, the legs step one after the other, the body bobs, '
                   'the cloak, hair and hat brim sway, the staff swings gently in front'),
    ('attack', 8, 1, 'pulls the staff back while the crystal glows brighter, then thrusts the staff forward to the left '
                     'to cast a magic bolt, then returns to the stance'),
    ('idle', 4, 1, 'stands in place breathing slowly, the cloak and hair drift gently, the crystal on the staff glows'),
)
PUSH = (0, 2, 2, 2, -4, -6, -4, -2)   # 공격 줄 칸마다 몸을 옮기는 양 (+ 뒤, - 앞=왼쪽). 마법이라 조금만 내디딘다

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    base_path = OUT / 'witch_base.png'
    if len(sys.argv) > 1:
        make_base(sys.argv[1], LOOK, WIDTH, SIZE, LEFT, FEET).save(base_path)
        print('base saved')
    base = Image.open(base_path).convert('RGBA')
    rows = {name: animate_pm(base, count, seed, action, SUBJECT) for name, count, seed, action in ROWS}
    sheet = build_sheet(base, rows, ROWS, PUSH)
    sheet.save(OUT / 'witch.png')
    echo(sheet).save(OUT / 'witch_echo.png')
