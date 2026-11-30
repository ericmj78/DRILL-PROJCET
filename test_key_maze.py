import unittest
from collections import deque
from stages import SKY_ROOMS, STEP
from world import World, Motion

class KeyMazeTest(unittest.TestCase):
    def test_each_room_requires_book_and_has_a_solvable_key_path(self):
        for room_index, number in SKY_ROOMS.items():
            with self.subTest(room=number):
                world = World(room_index, monster_echoes=['magic_book'])
                maze = world.key_maze
                start = maze.center(maze.start)
                self.assertFalse(world.maze_grab(*start))
                world.enemies = []
                world.step(Motion())
                for _ in range(round(1.1 / STEP)):
                    world.step(Motion())
                self.assertFalse(world.maze_grab(*start))
                self.assertIsNone(world.portal_opened_at)
                world.start_recording('magic_book')
                self.assertTrue(world.maze_grab(*start))
                # The key must not teleport directly through maze walls.
                world.maze_drag(*maze.center(maze.exit))
                self.assertEqual(maze.key, maze.start)
                paths = deque([(maze.start, [maze.start])])
                visited = {maze.start}
                while paths:
                    cell, path = paths.popleft()
                    if cell == maze.exit:
                        break
                    for nxt in maze.links[cell] - visited:
                        visited.add(nxt)
                        paths.append((nxt, path + [nxt]))
                else:
                    self.fail('미로의 출구가 연결되지 않았습니다')
                self.assertGreater(len(path), 10)
                for cell in path[1:]:
                    world.maze_drag(*maze.center(cell))
                self.assertTrue(maze.solved)
                self.assertIsNotNone(world.portal_opened_at)

if __name__ == '__main__':
    unittest.main()
