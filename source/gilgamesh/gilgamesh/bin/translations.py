#!/usr/bin/env python3
"""Check verse concordances and prepare English for LuaLaTeX; never build a book."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'bin'))
from verses import parse  # The same balanced-brace reader used by normalization.


def read_json(path):
    path = Path(path)
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='utf-8') as stream:
        return json.load(stream)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_if_changed(path, text):
    path = Path(path)
    if path.exists() and path.read_text() == text:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(text)
    temporary.replace(path)


def reference_key(value):
    match = re.fullmatch(r'(\d{2}):(\d+)([a-z]*)', value)
    if not match:
        raise ValueError('Invalid passage reference: ' + value)
    return int(match[1]), int(match[2]), match[3]


def reference(root=ROOT):
    """Read current TeX structure; commentary is deliberately outside the fingerprint."""
    corpus = read_json(root / 'corpus.json.gz')['records']
    result = {}
    for chapter in sorted((root / 'tex/01-gilgamesh').glob('*.tex')):
        text = chapter.read_text()
        heading = re.search(r'\\Chapter\{(\d+)\}', text)
        if not heading or int(heading[1]) != int(chapter.stem):
            raise ValueError('Chapter heading differs from its filename: ' + str(chapter))
        for number, args in enumerate(parse(text), 1):
            original, english = (text[a:b] for a, b in args[:2])
            result[f'{chapter.stem}:{number}'] = dict(
                original_sha256=digest(original.encode()),
                english_sha256=digest(english.encode()))
    if list(result) != [f"{r['chapter']}:{r['unit']}" for r in corpus]:
        raise ValueError('Corpus and TeX verse boundaries disagree')
    return result


def extracted_source(pdf):
    """Keep all PDF words, including the glossary, and remove only page furniture."""
    layout = subprocess.check_output(['pdftotext', '-layout', str(pdf), '-'], text=True)
    pages = [re.sub(r'^\s*\d+\s*\n', '', page).strip()
             for page in layout.split('\f') if page.strip()]
    text = '\n\n'.join(pages)
    titles = ['GILGAMESH KING IN URUK', 'THE COMING OF ENKIDU', 'THE FOREST JOURNEY',
              'ISHTAR AND GILGAMESH, AND THE DEATH OF ENKIDU',
              'THE SEARCH FOR EVERLASTING LIFE', 'THE STORY OF THE FLOOD',
              'THE RETURN', 'THE DEATH OF GILGAMESH', 'GLOSSARY OF NAMES']
    starts = [text.index(title) for title in titles]
    sections = []
    for index, title in enumerate(titles):
        part = text[starts[index] + len(title):
                    starts[index + 1] if index + 1 < len(starts) else len(text)]
        part = re.sub(r'\nCHAPTER \d+\s*$', '', part)
        part = re.sub(r'(?<=\w)-\n(?=\w)', '-', part)
        sections.append(dict(id=f'{index:02}' if index < 8 else 'glossary',
                             title=title, text=' '.join(part.split())))
    return sections


def concordance(root=ROOT):
    source = read_json(root / 'sources/nk-sanders-source.json')
    manifest = read_json(root / 'sources/nk-sanders-alignment.json')
    refs = reference(root)
    if manifest['reference_passages'] != refs:
        raise ValueError('George structure or English changed; reconcile the Sanders concordance')
    if digest((root / source['pdf']).read_bytes()) != source['pdf_sha256']:
        raise ValueError('Sanders PDF changed; re-extract and review the concordance')
    texts = {r['id']: r['text'] for r in source['sections']}
    if digest(json.dumps(source['sections'], ensure_ascii=False).encode()) != manifest['source_sha256']:
        raise ValueError('Extracted Sanders source changed; review its concordance')
    by_section, by_target = defaultdict(list), defaultdict(list)
    for chunk in manifest['chunks']:
        section, start, end, target = (chunk[k] for k in ('section', 'start', 'end', 'target'))
        if section == 'glossary' or section not in texts:
            raise ValueError('Unknown narrative section: ' + section)
        if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(texts[section]):
            raise ValueError('Invalid source span: ' + str(chunk))
        for offset in (start, end):
            if 0 < offset < len(texts[section]) and texts[section][offset-1].isalnum() and texts[section][offset].isalnum():
                raise ValueError('Source span splits a word: ' + target)
        ch, unit, suffix = reference_key(target)
        if target not in refs and (not suffix or (unit and f'{ch:02}:{unit}' not in refs)
                                   or f'{ch:02}:1' not in refs):
            raise ValueError('Unknown reference or insertion anchor: ' + target)
        by_section[section].append(chunk)
        by_target[target].append(chunk)
    for section in source['sections'][:8]:
        cursor = 0
        for chunk in sorted(by_section[section['id']], key=lambda c: c['start']):
            if chunk['start'] != cursor:
                raise ValueError(f"Missing or duplicated Sanders text at {section['id']}:{cursor}")
            cursor = chunk['end']
        if cursor != len(section['text']):
            raise ValueError('Incomplete Sanders section: ' + section['id'])
    if set(manifest['passages']) != set(refs) | set(by_target):
        raise ValueError('Every reference, omission and addition must have a passage record')
    rows = {}
    for target, passage in manifest['passages'].items():
        chunks = sorted(by_target[target], key=lambda c: (c['section'], c['start']))
        value = ' '.join(texts[c['section']][c['start']:c['end']].strip() for c in chunks)
        expected_status = 'addition' if target not in refs else 'corresponding' if value else 'absent'
        if passage['status'] != expected_status:
            raise ValueError('Incorrect omission/addition status: ' + target)
        for name in passage.get('provenance', []):
            if name not in manifest['provenance']:
                raise ValueError('Unknown provenance: ' + name)
        rows[target] = value
    return source, manifest, rows


def markdown(rows):
    result = defaultdict(str)
    for ref in sorted(rows, key=reference_key):
        chapter, unit = ref.split(':')
        result[chapter] += f'Gilgamesh {chapter}:{unit}\t{rows[ref]}\n'
    return dict(result)


def alignment_tsv(manifest):
    stream = io.StringIO()
    table = csv.writer(stream, delimiter='\t', lineterminator='\n')
    table.writerow(['reference', 'status', 'adapted', 'reordered', 'source_spans', 'provenance'])
    for ref, passage in sorted(manifest['passages'].items(), key=lambda pair: reference_key(pair[0])):
        chunks = [c for c in manifest['chunks'] if c['target'] == ref]
        table.writerow([ref, passage['status'], int(passage.get('adapted', False)),
                        int(passage.get('reordered', False)),
                        ';'.join(f"{c['section']}:{c['start']}-{c['end']}" for c in chunks),
                        ';'.join(passage.get('provenance', []))])
    return stream.getvalue()


def refresh(root=ROOT):
    source, manifest, rows = concordance(root)
    for chapter, text in markdown(rows).items():
        write_if_changed(root / 'nt/nk-sanders' / (chapter + '.md'), text)
    glossary = source['sections'][-1]
    write_if_changed(root / 'nt/nk-sanders/glossary.md', '# ' + glossary['title'] + '\n\n' + glossary['text'] + '\n')
    write_if_changed(root / 'nt/nk-sanders/alignment.tsv', alignment_tsv(manifest))


def read_translation(name, root=ROOT):
    if not re.fullmatch(r'[a-z][a-z0-9-]*', name):
        raise ValueError('Invalid translation name: ' + name)
    directory = root / 'nt' / name
    if not directory.is_dir():
        raise ValueError('Unknown translation: ' + name)
    rows = {}
    for path in sorted(directory.glob('[0-9][0-9].md')):
        for line in path.read_text().splitlines():
            match = re.fullmatch(r'Gilgamesh (\d{2}):(\d+[a-z]*)\t(.*)', line)
            if not match or match[1] != path.stem:
                raise ValueError('Malformed translation row: ' + str(path))
            ref = match[1] + ':' + match[2]
            if ref in rows:
                raise ValueError('Duplicate translation reference: ' + ref)
            rows[ref] = match[3]
    refs = reference(root)
    if set(refs) - set(rows):
        raise ValueError('Missing reference rows (use an explicit empty row for absence): ' +
                         ', '.join(sorted(set(refs) - set(rows), key=reference_key)))
    for ref in set(rows) - set(refs):
        ch, unit, suffix = reference_key(ref)
        if not suffix or (unit and f'{ch:02}:{unit}' not in refs) or f'{ch:02}:1' not in refs or not rows[ref]:
            raise ValueError('Invalid insertion: ' + ref)
    return rows


def check(root=ROOT, *, pdf=False):
    source, manifest, expected = concordance(root)
    if read_translation('nk-sanders', root) != expected:
        raise ValueError('Sanders Markdown differs from the reviewed source spans; run translations-refresh')
    for chapter, value in markdown(expected).items():
        if (root / 'nt/nk-sanders' / (chapter + '.md')).read_text() != value:
            raise ValueError('Sanders Markdown row order changed: ' + chapter)
    if (root / 'nt/nk-sanders/alignment.tsv').read_text() != alignment_tsv(manifest):
        raise ValueError('Alignment report is stale; run translations-refresh')
    glossary = source['sections'][-1]
    if (root / 'nt/nk-sanders/glossary.md').read_text() != '# ' + glossary['title'] + '\n\n' + glossary['text'] + '\n':
        raise ValueError('Sanders glossary differs from its source')
    george = read_translation('andrew-george', root)
    corpus = read_json(root / 'corpus.json.gz')['records']
    if george != {f"{r['chapter']}:{r['unit']}": r['nt'] for r in corpus}:
        raise ValueError('George Markdown differs from the retained corpus')
    # A verse edition keeps each reference line, including fragmentary ones.
    # Prose editions such as Sandars retain their existing paragraph format.
    verse_translations = {}
    for path in sorted((root / 'nt').glob('*/metadata.json')):
        metadata = read_json(path)
        if 'line_separator' not in metadata:
            continue
        name = path.parent.name
        separator = metadata['line_separator']
        if not isinstance(separator, str) or not separator.strip():
            raise ValueError('Invalid line separator: ' + name)
        rows = read_translation(name, root)
        if list(rows) != list(george):
            raise ValueError('Verse edition must retain reference rows in order: ' + name)
        for record in corpus:
            ref = f"{record['chapter']}:{record['unit']}"
            poetic_lines = rows[ref].split(separator)
            if len(poetic_lines) != len(record['nt_lines']) or any(not line.strip() for line in poetic_lines):
                raise ValueError('Verse line structure differs from George: ' + name + ' ' + ref)
        verse_translations[name] = sum(len(value.split(separator)) for value in rows.values())
    if pdf and extracted_source(root / source['pdf']) != source['sections']:
        raise ValueError('Fresh PDF extraction differs from the frozen source')
    return dict(reference_passages=len(george),
                sanders= dict(Counter(p['status'] for p in manifest['passages'].values())),
                source_spans=len(manifest['chunks']),
                narrative_words=sum(len(s['text'].split()) for s in source['sections'][:8]),
                glossary_words=len(glossary['text'].split()),
                verse_translations=verse_translations)


def tex_escape(text):
    escapes = {'\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '%': r'\%',
               '#': r'\#', '$': r'\$', '&': r'\&', '_': r'\_',
               '~': r'\textasciitilde{}', '^': r'\textasciicircum{}'}
    return ''.join(escapes.get(c, c) for c in text)


def lua_quote(text):
    # JSON's Unicode and control-character escapes are not Lua string escapes.
    return '"' + text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t') + '"'


def prepare(name, output, root=ROOT, *, monochrome=0):
    check(root)
    rows = read_translation(name, root)
    manifest = read_json(root / 'sources/nk-sanders-alignment.json') if name == 'nk-sanders' else {}
    metadata = read_json(root / 'nt' / name / 'metadata.json')
    separator = metadata.get('line_separator')
    lines = ['-- Generated from reviewed translation rows. No fuzzy lookup or fallback.',
             '-- Monochrome: ' + str(monochrome),
             'local M = {verses = {}, additions = {}}',
             'M.credit = ' + lua_quote(tex_escape(metadata['credit'])),
             'M.scope = ' + lua_quote(tex_escape(metadata['scope']))]
    for ref, value in sorted(rows.items(), key=lambda item: reference_key(item[0])):
        ch, unit, suffix = reference_key(ref)
        key = f'{ch}:{unit}'
        poetic_lines = value.split(separator) if separator else [value]
        english = ''.join(r'\eP{' + tex_escape(line) + '}' for line in poetic_lines) if value else ''
        passage = manifest.get('passages', {}).get(ref, {})
        for provenance in passage.get('provenance', []) if passage.get('show_note', True) else []:
            note = manifest['provenance'][provenance]['note']
            english += r'\GilgameshSourceNote{' + tex_escape(note) + '}'
        if suffix:
            lines.append(f'M.additions[{lua_quote(key)}] = M.additions[{lua_quote(key)}] or {{}}')
            command = r'\GilgameshAddition{' + str(unit) + suffix + '}{' + english + '}'
            lines.append(f'table.insert(M.additions[{lua_quote(key)}], {lua_quote(command)})')
        else:
            lines.append(f'M.verses[{lua_quote(key)}] = {lua_quote(english)}')
    lines += [
        'function M.english(chapter, verse)',
        '  local key = tostring(tonumber(chapter)) .. ":" .. tostring(tonumber(verse))',
        '  assert(M.verses[key] ~= nil, "Missing English verse: " .. key)',
        '  return M.verses[key]',
        'end',
        'function M.after(chapter, verse)',
        '  local key = tostring(tonumber(chapter)) .. ":" .. tostring(tonumber(verse))',
        '  return table.concat(M.additions[key] or {}, "\\n")',
        'end', 'return M', '']
    write_if_changed(output, '\n'.join(lines))


def migrate(root=ROOT):
    """Rehome shared normalization's English output and its existing checksum entries."""
    old, new = root / 'nt/01-gilgamesh', root / 'nt/andrew-george'
    if old.exists():
        if any(path.suffix != '.md' for path in old.iterdir()):
            raise ValueError('Unexpected files in the old English directory; preserve them before migration')
        new.mkdir(exist_ok=True)
        for path in sorted(old.glob('*.md')):
            destination = new / path.name
            if destination.exists() and destination.read_bytes() != path.read_bytes():
                raise ValueError('Refusing to overwrite changed George text: ' + str(destination))
        for path in sorted(old.glob('*.md')):
            path.replace(new / path.name)
        old.rmdir()
    path = root / 'generated.json.gz'
    generated = read_json(path)
    updated = {key.replace('nt/01-gilgamesh/', 'nt/andrew-george/'): value
               for key, value in generated.items()}
    if updated != generated:
        data = json.dumps(updated, ensure_ascii=False, indent=2).encode() + b'\n'
        path.write_bytes(gzip.compress(data, mtime=0))


def normalize(root=ROOT):
    # Check before shared export can delete its former, now renamed output files.
    check(root)
    subprocess.run([sys.executable, str(root.parent / 'bin/logos.py'), 'normalize', root.name],
                   cwd=root, check=True)
    migrate(root)
    refresh(root)
    check(root)


def review(output, root=ROOT):
    source, manifest, rows = concordance(root)
    george = read_translation('andrew-george', root)
    stream = io.StringIO()
    table = csv.writer(stream, delimiter='\t', lineterminator='\n')
    table.writerow(['reference', 'status', 'George', 'Sandars', 'provenance', 'reordered'])
    for ref in sorted(rows, key=reference_key):
        passage = manifest['passages'][ref]
        table.writerow([ref, passage['status'], george.get(ref, ''), rows[ref],
                        '; '.join(passage['provenance']), int(passage['reordered'])])
    write_if_changed(output, stream.getvalue())


def main():
    if len(sys.argv) > 1 and sys.argv[1] == 'shared':
        action = sys.argv[2] if len(sys.argv) > 2 else 'help'
        selected = os.environ.get('GILGAMESH_TRANSLATION', 'andrew-george')
        if selected != 'andrew-george' and (action in ('pdf', 'suite') or action.startswith(('ebook', 'kdp', 'lulu'))):
            raise SystemExit('The shared publication commands use George. Use make sanders, sanders-bw, or logos for the selected reading PDF.')
        if len(sys.argv) > 2 and sys.argv[2] == 'normalize':
            normalize()
        else:
            subprocess.run([sys.executable, str(ROOT.parent / 'bin/logos.py'), *sys.argv[2:]],
                           cwd=ROOT, check=True)
            if len(sys.argv) > 2 and sys.argv[2] == 'import':
                migrate()
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['check', 'refresh', 'prepare', 'migrate', 'normalize', 'review'])
    parser.add_argument('--pdf', action='store_true', help='also re-extract the supplied PDF')
    parser.add_argument('--translation', default='nk-sanders')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--monochrome', type=int, choices=(0, 1), default=0)
    args = parser.parse_args()
    try:
        if args.command == 'check':
            print(json.dumps(check(pdf=args.pdf), indent=2))
        elif args.command == 'refresh':
            refresh()
        elif args.command in ('prepare', 'review'):
            if args.output is None:
                parser.error(args.command + ' requires --output')
            if args.command == 'prepare':
                prepare(args.translation, args.output, monochrome=args.monochrome)
            else:
                review(args.output)
        elif args.command == 'migrate':
            migrate()
        else:
            normalize()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, str(error) + '\n')


if __name__ == '__main__':
    main()
