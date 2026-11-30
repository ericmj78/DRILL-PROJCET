import unittest

from world import WAVE_LIFE, World


def crawler_at(w, x):
    enemy = next(e for e in World(1).enemies if e.spawn.kind == 'crawler')   # 2스테이지 거미를 빌려 온다
    w.enemies = [enemy]
    enemy.actor.x, enemy.actor.floor = x, w.player.floor
    return enemy


class SkillTests(unittest.TestCase):
    """보스를 쓰러뜨릴 때마다 열리는 본체 스킬: 회전 베기(간수 다음), 검기 날리기(대마녀 다음)."""

    def test_unlock_order(self):
        self.assertFalse(any(World(i).spin for i in (0, 1, 2)))
        self.assertTrue(World(3).spin and not World(3).wave)
        self.assertTrue(World(6).spin and World(6).wave)

    def test_spin_hits_behind_but_slash_does_not(self):
        for kind, hit in (('slash', False), ('spin', True)):
            w = World(3)
            enemy = crawler_at(w, w.player.x - 50)   # 등 뒤
            w.player.facing = 1
            health = enemy.health
            w._attack(kind)
            w._apply_attack()
            self.assertEqual(enemy.health < health, hit, kind)

    def test_locked_skill_does_nothing(self):
        w = World(2)
        w.enemies = []
        w.step(attack='spin')
        self.assertEqual(w.attack_flash, 0)

    def test_independent_skill_cooldowns(self):
        w = World(6)
        w.enemies = []
        w.step(attack='spin')
        self.assertEqual(w.skill_cooldowns['spin'], 2.0)
        self.assertEqual(w.skill_cooldowns['wave'], 0.0)
        w.attack_cooldown = 0
        w.step(attack='spin')
        self.assertLess(w.skill_cooldowns['spin'], 2.0)  # 재사용되지 않음
        w.step(attack='wave')
        self.assertEqual(w.skill_cooldowns['wave'], 3.0)
        for _ in range(121):
            w.step()
        self.assertEqual(w.skill_cooldowns['spin'], 0)
        self.assertGreater(w.skill_cooldowns['wave'], 0)
        for _ in range(60):
            w.step()
        self.assertEqual(w.skill_cooldowns['wave'], 0)

    def test_wave_flies_and_hits_far_enemy(self):
        w = World(6)
        w.player.facing = 1
        enemy = crawler_at(w, w.player.x + 300)
        enemy.actor.base = w.player.base
        health = enemy.health
        w.step(attack='wave')
        self.assertEqual(len(w.waves), 1)
        for _ in range(round(WAVE_LIFE * 60) + 5):
            w.step()
        self.assertTrue(enemy.health < health or enemy not in w.enemies)
        self.assertEqual(w.waves, [])


if __name__ == '__main__':
    unittest.main()
