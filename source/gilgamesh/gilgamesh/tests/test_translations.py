"""Text conservation, editorial anchors and the actual selection hook; no book build."""
from contextlib import contextmanager
import copy
import gzip
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('translations', ROOT / 'bin/translations.py')
translation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(translation)


@contextmanager
def edition_copy():
    with tempfile.TemporaryDirectory(prefix='gilgamesh-text-') as directory:
        root = Path(directory)
        for name in ('nt', 'tex'):
            shutil.copytree(ROOT / name, root / name)
        (root / 'sources').mkdir()
        for name in ('nk-sanders-source.json', 'nk-sanders-alignment.json'):
            shutil.copyfile(ROOT / 'sources' / name, root / 'sources' / name)
        (root / 'corpus.json.gz').symlink_to(ROOT / 'corpus.json.gz')
        (root / 'translations').mkdir()
        (root / 'translations/gilgamesh-nk-sanders.pdf').symlink_to(ROOT / 'translations/gilgamesh-nk-sanders.pdf')
        yield root


class TranslationTests(unittest.TestCase):
    def test_logos_keeps_georges_poetic_structure_and_recovered_material(self):
        rows = translation.read_translation('logos-demos')
        george = translation.read_translation('andrew-george')
        self.assertEqual(list(rows), list(george))
        self.assertEqual(translation.check()['verse_translations']['logos-demos'], 2492)
        self.assertTrue(all(rows.values()))
        self.assertIn('mother monkeys', rows['05:3'])
        self.assertIn('wasteland', rows['05:50'])
        self.assertIn('Thirty thousand', rows['11:17'])
        self.assertIn('underworld', rows['12:7'])
        self.assertNotIn('fill your belly', '\n'.join(rows.values()))

    def test_verse_editions_reject_lost_lines_empty_lines_insertions_and_reordering(self):
        with edition_copy() as root:
            path = root / 'nt/logos-demos/01.md'
            original = path.read_text()
            lines = original.splitlines()
            mutations = {
                'merged line': original.replace(' | ', ' ', 1),
                'empty line': original.replace(lines[0].split('\t', 1)[1].split(' | ', 1)[0], '', 1),
                'insertion': original + 'Gilgamesh 01:1a\tAn extra passage.\n',
                'reordering': '\n'.join([lines[1], lines[0], *lines[2:]]) + '\n',
            }
            for change, text in mutations.items():
                with self.subTest(change=change):
                    path.write_text(text)
                    with self.assertRaisesRegex(ValueError, 'Verse line structure|reference rows in order'):
                        translation.check(root)

    def test_full_pdf_and_all_reference_passages_are_accounted_for(self):
        result = translation.check(pdf=True)
        self.assertEqual(result['reference_passages'], 566)
        self.assertEqual(result['sanders'], dict(addition=59, corresponding=429, absent=137))
        self.assertEqual(result['narrative_words'], 17892)
        self.assertEqual(result['glossary_words'], 2001)

    def test_additions_have_their_own_anchors_and_no_borrowed_original(self):
        _, manifest, rows = translation.concordance()
        self.assertIn('Shamash the glorious sun', rows['01:13a'])
        self.assertEqual(manifest['passages']['01:13a']['provenance'], ['hittite-gifts'])
        self.assertIn('fill your belly', rows['10:17a'])
        self.assertIn('who seized and killed', rows['10:14a'])
        self.assertNotIn('who seized and killed', rows['10:14'])
        self.assertIn('sword to the neck', rows['05:49'])
        self.assertEqual(rows['05:44'], 'Enkidu said, ‘Do not listen, Gilgamesh: this Humbaba must die. Kill Humbaba first and his servants after.’')
        self.assertIn('peeled off his clothes', rows['07:9'])
        self.assertIn('So Enkidu lay', rows['07:1b'])
        self.assertEqual(rows['12:1'], '')
        self.assertIn('will not rise again', rows['11:82c'])
        self.assertIn('This too was the work', rows['11:82a'])
        self.assertNotIn('This too was the work', rows['01:1'])

    def test_source_loss_and_duplicate_coverage_fail_closed(self):
        with edition_copy() as root:
            path = root / 'sources/nk-sanders-alignment.json'
            original = json.loads(path.read_text())
            for change in ('gap', 'overlap'):
                data = copy.deepcopy(original)
                data['chunks'][0]['end'] += 1 if change == 'overlap' else -1
                path.write_text(json.dumps(data))
                with self.subTest(change=change), self.assertRaisesRegex(ValueError, 'Missing or duplicated|splits a word'):
                    translation.concordance(root)

    def test_missing_and_edited_translation_rows_do_not_fall_back_to_george(self):
        with edition_copy() as root:
            path = root / 'nt/nk-sanders/01.md'
            original = path.read_text()
            path.write_text('\n'.join(original.splitlines()[1:]) + '\n')
            with self.assertRaisesRegex(ValueError, 'differs|Missing reference'):
                translation.check(root)
            path.write_text(original.replace('I WILL proclaim', 'I shall proclaim', 1))
            with self.assertRaisesRegex(ValueError, 'differs'):
                translation.check(root)

    def test_commentary_edits_are_accepted_but_reference_changes_require_review(self):
        with edition_copy() as root:
            path = root / 'tex/01-gilgamesh/01.tex'
            text = path.read_text()
            args = translation.parse(text)[0]
            a, b = args[2]
            text = text[:a] + '\nNew commentary with {nested braces}.\n' + text[b:]
            path.write_text(text)
            self.assertEqual(translation.check(root)['reference_passages'], 566)
            path.write_text(text.replace('He who saw the Deep', 'He who saw the Sea', 1))
            with self.assertRaisesRegex(ValueError, 'reconcile'):
                translation.check(root)

    def test_migration_preserves_text_and_updates_shared_checksums(self):
        with tempfile.TemporaryDirectory(prefix='gilgamesh-migrate-') as directory:
            root = Path(directory)
            old = root / 'nt/01-gilgamesh'
            old.mkdir(parents=True)
            content = 'Gilgamesh 01:1\tReference English.\n'
            (old / '01.md').write_text(content)
            data = {'nt/01-gilgamesh/01.md': translation.digest(content.encode()), 'content.tex': 'other'}
            (root / 'generated.json.gz').write_bytes(gzip.compress(json.dumps(data).encode()))
            translation.migrate(root)
            self.assertFalse(old.exists())
            self.assertEqual((root / 'nt/andrew-george/01.md').read_text(), content)
            self.assertIn('nt/andrew-george/01.md', translation.read_json(root / 'generated.json.gz'))
            translation.migrate(root)

    def test_conflicting_reference_text_is_protected_during_migration(self):
        with tempfile.TemporaryDirectory(prefix='gilgamesh-conflict-') as directory:
            root = Path(directory)
            for name, value in [('01-gilgamesh', 'old'), ('andrew-george', 'edited')]:
                path = root / 'nt' / name
                path.mkdir(parents=True)
                (path / '01.md').write_text(value)
            with self.assertRaisesRegex(ValueError, 'Refusing to overwrite'):
                translation.migrate(root)
            self.assertEqual((root / 'nt/01-gilgamesh/01.md').read_text(), 'old')

    def test_lua_is_deterministic_escaped_and_strict_about_missing_keys(self):
        with tempfile.TemporaryDirectory(prefix='gilgamesh-lua-') as directory:
            output = Path(directory) / 'translation.lua'
            translation.prepare('nk-sanders', output)
            before = output.stat().st_mtime_ns
            translation.prepare('nk-sanders', output)
            self.assertEqual(output.stat().st_mtime_ns, before)
            sample = '\\{}#$%&_~^ "quotes"\n\t'
            script = Path(directory) / 'check.lua'
            script.write_text('local M = dofile(' + translation.lua_quote(str(output)) + ')\n' +
                'assert(M.english("01", 1):find("This was the man", 1, true))\n' +
                'assert(M.english(12, 1) == "")\n' +
                'assert(not pcall(M.english, 1, 999))\n' +
                'assert(M.after(1, 13):find("\\\\GilgameshAddition{13a}", 1, true))\n' +
                'assert(' + translation.lua_quote(sample) + ' == string.char(' +
                ','.join(str(n) for n in sample.encode()) + '))\n')
            subprocess.run(['texlua', str(script)], check=True, capture_output=True, text=True)

    def test_actual_tex_hook_preserves_all_numbers_originals_and_comments(self):
        for name in ('nk-sanders', 'logos-demos'):
            with self.subTest(translation=name):
                self.assert_tex_hook_preserves_reference(name)

    def assert_tex_hook_preserves_reference(self, name):
        # An article with boxed synthetic rows exercises the real hook. It inputs
        # no book, front matter, chapter TeX or cuneiform and ships no pages.
        with tempfile.TemporaryDirectory(prefix='gilgamesh-hook-') as directory:
            temp = Path(directory)
            output = temp / 'translation.lua'
            translation.prepare(name, output)
            rows = translation.read_translation(name)
            expected = []
            fixture = [r'\documentclass{article}', r'\usepackage{xcolor}',
                       r'\newcounter{VerseNumber}', r'\let\EnglishFont\normalfont',
                       r'\long\def\eP#1{\typeout{ENGLISH-LINE}#1\par}',
                       r'\newcommand{\Chapter}[1]{\def\CurrentChapter{#1}\setcounter{VerseNumber}{0}}',
                       r'\long\def\Verse#1#2#3{\stepcounter{VerseNumber}'
                       r'\typeout{ROW:\CurrentChapter:\theVerseNumber:OT=\detokenize{#1}:COMMENT=\detokenize{#3}}'
                       r'\setbox0=\vbox{#2}}',
                       r'\def\GilgameshTranslationFile{' + str(output) + '}',
                       r'\input{' + str(ROOT / 'tex/translation.tex') + '}',
                       r'\begin{document}\setbox2=\vbox\bgroup']
            for chapter in range(1, 13):
                fixture.append(r'\Chapter{' + str(chapter) + '}')
                for ref in sorted(rows, key=translation.reference_key):
                    ch, number, suffix = translation.reference_key(ref)
                    if ch != chapter:
                        continue
                    if suffix:
                        expected.append(f'ROW:{ch}:{number}{suffix}:OT=:COMMENT=')
                    else:
                        label = f'{ch}:{number}'
                        expected.append(f'ROW:{label}:OT=original-{label}:COMMENT=comment-{label}')
                        fixture.append(r'\Verse{original-' + label + r'}{INLINE-MUST-NOT-PRINT}{comment-' + label + '}')
            fixture.append(r'\egroup\end{document}')
            (temp / 'hook.tex').write_text('\n'.join(fixture))
            environment = dict(os.environ, TEXMFVAR=str(temp / 'cache'), TEXMFCACHE=str(temp / 'cache'))
            result = subprocess.run(['lualatex', '-halt-on-error', '-interaction=nonstopmode', 'hook.tex'],
                                    cwd=temp, env=environment, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout[-6000:] + result.stderr)
            actual = re.findall(r'^ROW:.*$', (temp / 'hook.log').read_text(), re.M)
            self.assertEqual(actual, expected)
            separator = translation.read_json(ROOT / 'nt' / name / 'metadata.json').get('line_separator')
            expected_lines = sum(len(text.split(separator)) if separator else 1
                                 for text in rows.values() if text)
            self.assertEqual((temp / 'hook.log').read_text().count('ENGLISH-LINE'), expected_lines)
            self.assertFalse((temp / 'hook.pdf').exists(), 'The hook fixture must ship no pages')

    def test_logos_make_target_builds_its_own_pdf_then_opens_it_in_a_dry_run(self):
        result = subprocess.run(['make', '-n', 'logos'], cwd=ROOT, check=True, capture_output=True, text=True)
        self.assertIn('TRANSLATION=logos-demos', result.stdout)
        self.assertIn('-output-directory=build/logos-demos', result.stdout)
        self.assertIn('GilgameshTranslationFile', result.stdout)
        self.assertIn('xdg-open "build/logos-demos/master.pdf"', result.stdout)

    def test_sanders_make_target_only_in_a_dry_run(self):
        result = subprocess.run(['make', '-n', 'sanders'], cwd=ROOT, check=True, capture_output=True, text=True)
        self.assertIn('TRANSLATION=nk-sanders', result.stdout)
        self.assertIn('-output-directory=build/nk-sanders', result.stdout)
        self.assertIn('GilgameshTranslationFile', result.stdout)
        self.assertIn('-jobname=master', result.stdout)

    def test_reused_build_directory_updates_only_when_selection_changes(self):
        # Depend on the real preparation rule, but replace the PDF consumer
        # with a plain marker. This never invokes the book's build target.
        with tempfile.TemporaryDirectory(prefix='gilgamesh-cache-') as directory:
            temp = Path(directory)
            output = temp / 'translation.lua'
            marker = temp / 'consumer'
            fixture = temp / 'cache.mk'
            fixture.write_text('include Makefile\n' + str(marker) + ': ' + str(output) + '\n'
                               '\t@echo updated >> ' + str(marker) + '\n')
            def run(name, monochrome=0):
                subprocess.run(['make', '-f', str(fixture), str(marker), 'BUILD=' + str(temp),
                                'TRANSLATION=' + name, 'MONOCHROME=' + str(monochrome)],
                               cwd=ROOT, check=True, capture_output=True, text=True)
            run('nk-sanders')
            run('nk-sanders')
            self.assertEqual(marker.read_text().splitlines(), ['updated'])
            run('andrew-george')
            self.assertEqual(len(marker.read_text().splitlines()), 2)
            run('andrew-george', 1)
            self.assertEqual(len(marker.read_text().splitlines()), 3)

    def test_shared_publication_command_refuses_an_unsupported_selection(self):
        environment = dict(os.environ, GILGAMESH_TRANSLATION='nk-sanders')
        result = subprocess.run([os.sys.executable, 'bin/translations.py', 'shared', 'ebook', '01-gilgamesh'],
                                cwd=ROOT, env=environment, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Use make sanders', result.stderr)

    def test_shared_renderer_handles_long_additions_and_empty_english_in_both_styles(self):
        # Exercise the production column slicer on synthetic article content,
        # including repeated measurement of the selected English. No book inputs.
        shared = (ROOT.parent / 'bin/shared/interior.tex').read_text()
        renderer = shared[shared.index('% Same column geometry'):shared.index(r'\let\Sentence\Verse')]
        for monochrome in (0, 1):
            with self.subTest(monochrome=monochrome), tempfile.TemporaryDirectory(prefix='gilgamesh-columns-') as directory:
                temp = Path(directory)
                english = r'\eP{Selected English marker.}'
                addition = (r'\GilgameshAddition{1a}{\eP{ADDITION START. ' +
                            'The traveller crossed the river. ' * 200 +
                            r' ADDITION END.}\GilgameshSourceNote{Grey provenance marker.}}')
                (temp / 'translation.lua').write_text('return {credit="Fixture", scope="Fixture", '
                    'english=function(ch,v) if v==1 then return ' + translation.lua_quote(english) +
                    ' else return "" end end, after=function(ch,v) if v==1 then return ' +
                    translation.lua_quote(addition) + ' else return "" end end}\n')
                fixture = '\n'.join([
                    r'\documentclass{article}', r'\usepackage{xcolor,needspace,hyperref}',
                    r'\def\EnglishFont{\normalfont}\def\OriginalFont{\normalfont}',
                    r'\def\englishsize{\normalsize}\def\hebrewsize{\normalsize}',
                    r'\def\LogosMonochrome{' + str(monochrome) + '}',
                    r'\colorlet{TextColor}{black}\colorlet{RuleColor}{black}\colorlet{CommentaryInk}{red}',
                    r'\def\BookTitle{Fixture}\newcounter{VerseNumber}',
                    r'\long\def\eP#1{#1\par}',
                    r'\newcommand{\Chapter}[1]{\def\CurrentChapter{#1}\setcounter{VerseNumber}{0}}',
                    renderer,
                    r'\def\GilgameshTranslationFile{' + str(temp / 'translation.lua') + '}',
                    r'\input{' + str(ROOT / 'tex/translation.tex') + '}',
                    r'\begin{document}\hypertarget{chapter.1}{}\Chapter{1}',
                    r'\Verse{Original first marker.}{INLINE LEAK}{Commentary first marker.}',
                    r'\Verse{Original second marker.}{INLINE LEAK}{Commentary second marker.}',
                    r'\typeout{FINAL-COUNTER:\theVerseNumber}\end{document}',
                ])
                (temp / 'columns.tex').write_text(fixture)
                environment = dict(os.environ, TEXMFVAR=str(temp / 'cache'), TEXMFCACHE=str(temp / 'cache'))
                result = subprocess.run(['lualatex', '-halt-on-error', '-interaction=nonstopmode', 'columns.tex'],
                                        cwd=temp, env=environment, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stdout[-5000:] + result.stderr)
                text = subprocess.check_output(['pdftotext', str(temp / 'columns.pdf'), '-'], text=True)
                for marker in ['Selected English marker.', 'ADDITION START.', 'ADDITION END.',
                               'Grey provenance marker.', 'Original first marker.', 'Original second marker.',
                               'Commentary first marker.', 'Commentary second marker.']:
                    self.assertEqual(' '.join(text.split()).count(marker), 1, marker)
                self.assertNotIn('INLINE LEAK', text)
                self.assertIn('FINAL-COUNTER:2', (temp / 'columns.log').read_text())


if __name__ == '__main__':
    unittest.main()
