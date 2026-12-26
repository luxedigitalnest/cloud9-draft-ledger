import unittest
from engine import analyze


class DraftTests(unittest.TestCase):
    def test_rank(self):
        self.assertEqual(analyze([], [], [], 'top')[0]['name'], 'Ornn')

    def test_history_exclusion(self):
        self.assertNotIn('Garen', [x['name'] for x in analyze(['Garen'], [], [], 'top')])

    def test_ban_exclusion(self):
        self.assertEqual(analyze(['Garen'], [], ['Ornn', 'Shen'], 'top'), [])

    def test_conflicting_pick(self):
        with self.assertRaises(ValueError):
            analyze(['Garen'], ['Garen'], [], 'top')

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            analyze([], [], ['Jinx', 'Jinx'], 'bot')

    def test_unknown(self):
        with self.assertRaises(ValueError):
            analyze(['Unknown'], [], [], 'top')
        with self.assertRaises(ValueError):
            analyze([], [], [], 'unknown')

    def test_coach_weights(self):
        result = analyze([], [], [], 'top', {'pressure': 100, 'teamfight': 0, 'flex': 0})
        self.assertEqual(result[0]['name'], 'Garen')
        with self.assertRaises(ValueError):
            analyze([], [], [], 'top', {'pressure': 0, 'teamfight': 0, 'flex': 0})
        with self.assertRaises(ValueError):
            analyze([], [], [], 'top', {'pressure': -1, 'teamfight': 1, 'flex': 1})


if __name__ == '__main__':
    unittest.main()
