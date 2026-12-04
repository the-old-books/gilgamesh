"""The interlinear preserves source words, damage, gaps, and commentary anchors."""
import importlib.util
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('interlinear', ROOT / 'bin/interlinear.py')
interlinear = importlib.util.module_from_spec(spec)
spec.loader.exec_module(interlinear)


class InterlinearTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = interlinear.erech_lines()
        cls.passages = interlinear.passages()

    def test_opening_signs_keep_the_source_damage_states(self):
        words = self.lines['SB|1|1']['words']
        self.assertEqual([w['normalized'] for w in words], ['ša', 'nagba', 'īmuru', 'išdī', 'māti'])
        self.assertEqual([s['state'] for s in words[3]['signs']], ['d', 'o'])
        self.assertEqual([s['reading'] for s in words[3]['signs']], ['iš', 'di'])
        self.assertEqual(words[3]['gloss'], 'the foundation')
        self.assertEqual(words[3]['witness'], 'I:1')

    def test_words_without_spelling_do_not_acquire_invented_signs(self):
        word = interlinear.word_data(dict(ref='petû', tr='pitē-ma', display='[pitē-ma]',
            g='Open', rk='part'), {})
        self.assertEqual(word['signs'], [])
        self.assertEqual(word['normalized'], 'pitē-ma')
        self.assertEqual(word['spelling'], 'unavailable')

    def test_unencoded_word_is_not_misrepresented_as_one_syllable(self):
        sign = interlinear.signs('b0akala', {})[0]
        self.assertEqual(sign['glyph'], '')
        self.assertEqual(sign['state'], 'b')

    def test_determinatives_are_kept_as_unpronounced_signs(self):
        sign = interlinear.signs('o1d', {'d': '𒀭'})[0]
        self.assertTrue(sign['det'])
        self.assertEqual(sign['glyph'], '𒀭')

    def test_every_source_word_in_each_retained_line_survives(self):
        for passage in self.passages.values():
            for line in passage['lines']:
                if line['id'] in self.lines:
                    self.assertEqual(line['words'], self.lines[line['id']]['words'])
        gaps = [w for p in self.passages.values() for line in p['lines'] for w in line['words']
                if w['lemma'] in ('lacuna', 'illegible')]
        self.assertGreater(len(gaps), 100)

    def test_passage_anchors_cover_all_twelve_tablets_in_order(self):
        data = interlinear.check()
        self.assertEqual(len(data), 566)
        self.assertEqual({p['chapter'] for p in data.values()}, set(range(1, 13)))
        self.assertEqual(list(data)[0], '01:1')
        self.assertEqual(list(data)[-1], '12:7')

    def test_missing_lines_and_uncollated_catchlines_are_explicit(self):
        self.assertEqual(self.passages['02:6']['missing'], ['SB|2|a1′'])
        for ref in ['02:26', '03:1']:
            for line in self.passages[ref]['lines']:
                for word in line['words']:
                    self.assertEqual(word['gloss'], '[gloss unavailable]')
                    self.assertTrue(all(s['state'] == 'b' for s in word['signs']))

    def test_lua_output_is_deterministic_and_retains_unicode(self):
        a = interlinear.lua(self.passages['01:1'])
        self.assertEqual(a, interlinear.lua(self.passages['01:1']))
        self.assertIn('īmuru', a)
        self.assertIn('𒈠', a)


if __name__ == '__main__':
    unittest.main()
