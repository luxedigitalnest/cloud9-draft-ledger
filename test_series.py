import json
import shutil
import subprocess
import unittest
from pathlib import Path

from engine import analyze_series, advance_series


class SeriesTests(unittest.TestCase):
    def test_trace_multiple_reasons(self):
        result = analyze_series([['Garen'], ['Ornn']], [], ['Garen'], 'top')
        self.assertEqual(result['game'], 3)
        self.assertEqual(result['excluded'], [
            {'name': 'Garen', 'reasons': ['Used in game 1', 'Current ban']},
            {'name': 'Ornn', 'reasons': ['Used in game 2']},
        ])
        self.assertEqual([x['name'] for x in result['candidates']], ['Shen'])

    def test_advance_and_no_candidate(self):
        games = [['Garen']]
        updated = advance_series(games, ['Ornn'], ['Shen'])
        self.assertEqual(updated, [['Garen'], ['Ornn']])
        self.assertEqual(games, [['Garen']])
        self.assertEqual(analyze_series(updated, [], ['Shen'], 'top')['candidates'], [])

    def test_invalid_prior_and_current_pick(self):
        for games in [[['Garen'], ['Garen']], [[]], [['Unknown']]]:
            with self.subTest(games=games), self.assertRaises(ValueError):
                analyze_series(games, [], [], 'top')
        with self.assertRaises(ValueError):
            advance_series([['Garen']], ['Garen'], [])
        with self.assertRaises(ValueError):
            advance_series([], [], [])

    @unittest.skipUnless(shutil.which('node'), 'Node.js not installed')
    def test_javascript_parity(self):
        script = Path(__file__).with_name('index.html').read_text().split('<script>')[1].split('window.DraftLedger=')[0]
        cases = [([['Garen'], ['Ornn']], [], ['Garen'], 'top'),
                 ([], ['Vi'], ['Maokai'], 'jungle'), ([], [], [], 'mid'),
                 ([['Nami', 'Braum']], [], ['Leona'], 'support')]
        for args in cases:
            with self.subTest(args=args):
                program = script + '\nconsole.log(JSON.stringify(analyzeSeries(...' + json.dumps(args) + ')));'
                observed = json.loads(subprocess.check_output(['node', '-e', program], text=True))
                self.assertEqual(observed, analyze_series(*args))


if __name__ == '__main__':
    unittest.main()
