#!/usr/bin/env python3
"""Join Erech's words to the existing commentary passages; emit data for LuaTeX.

No translation, sign spelling, or English-to-Akkadian alignment is inferred.
The raw Erech files own the interlinear; the retained corpus owns George's
passage boundaries. Authored English and commentary remain in the chapter TeX.
"""
from __future__ import annotations

import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'bin'))
from gilgamesh import sign_key
from verses import parse

ROMAN = ('I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII')


def read_json(path):
    with (gzip.open(path, 'rt') if str(path).endswith('.gz') else open(path)) as f:
        return json.load(f)


def signs(code, values):
    result = []
    for token in code.split():
        match = re.fullmatch(r'([odbx])([01])(.+)', token)
        if not match:
            raise ValueError('Unrecognized Erech sign: ' + token)
        state, det, reading = match.groups()
        # Some source tokens contain an entire normalized word instead of a
        # sign value. A missing encoding is not a license to invent a spelling.
        glyph = values.get(sign_key(reading), '')
        if not glyph or not all(0x12000 <= ord(c) <= 0x1254F for c in glyph):
            glyph = ''
        result.append(dict(state=state, det=det == '1', reading=reading, glyph=glyph))
    return result


def word_data(word, values):
    chosen = word.get('wc')
    spelling = (word.get('spell') or [None])[0]
    code = chosen['cun'] if chosen else spelling[2] if spelling else ''
    return dict(normalized=word.get('tr', ''), display=word.get('display', ''),
                gloss=word['g'], alternate=word.get('galt', ''),
                restored=word.get('rk', ''), lemma=word['ref'],
                witness=chosen['ms'] if chosen else spelling[0] if spelling else '',
                spelling='witness' if chosen else 'restored' if spelling else 'unavailable',
                signs=signs(code, values))


def erech_lines(root=ROOT):
    values = read_json(root / 'sources/george-sign-values.json.gz')['values']
    lines = {}
    for path in sorted((root / 'src/0-library-of-erech').glob('p*.json')):
        for passage in read_json(path).values():
            starts = passage['lineStarts'] + [len(passage['words'])]
            if len(starts) != len(passage['lineLabels']) + 1 or starts[0] != 0:
                raise ValueError('Invalid line boundaries: ' + passage['id'])
            for index, label in enumerate(passage['lineLabels']):
                label = label.replace("'", '′').replace('-', '–')
                key = f"SB|{passage['chapter']}|{label}"
                if key in lines:
                    raise ValueError('Duplicate line: ' + key)
                lines[key] = dict(id=key, label=label, passage=passage['id'],
                    source=str(path.relative_to(root)),
                    words=[word_data(w, values)
                           for w in passage['words'][starts[index]:starts[index+1]]])
    return lines


def fallback_lines(record):
    """Keep the three supplied/catchline readings whose Erech words are absent."""
    result = []
    for sign_line in record['cuneiform_line_signs']:
        words, current = [], []
        for sign in sign_line + [dict(state='space')]:
            if sign['state'] == 'space':
                if current:
                    first = current[0]
                    words.append(dict(normalized=first.get('normalized', ''),
                        display=first.get('normalized', ''), gloss='[gloss unavailable]',
                        alternate='', restored='all', lemma='', witness='',
                        spelling='retained supplied reading',
                        signs=[dict(glyph=s['glyph'], reading=s.get('reading', ''),
                                    state='b', det=s.get('role') == 'Determinative')
                               for s in current]))
                    current = []
            else:
                current.append(sign)
        if words:
            source = next(s['source']['source_line'] for s in sign_line if s.get('source'))
            result.append(dict(id=source, label=source.split('|')[-1],
                               words=words, source='corpus.json.gz', passage=''))
    return result


def passages(root=ROOT):
    lines = erech_lines(root)
    records = read_json(root / 'corpus.json.gz')['records']
    result = {}
    for record in records:
        key = f"{record['chapter']}:{record['unit']}"
        refs = record['source_line_ids']
        selected = [lines[ref] for ref in refs if ref in lines]
        if not refs:
            selected = fallback_lines(record)
        missing = [ref for ref in refs if ref not in lines]
        if not selected:
            raise ValueError('Passage has no original: ' + key)
        labels = [line['label'] for line in selected]
        groups = []
        for label in labels:
            if groups and label.isdigit() and groups[-1][-1].isdigit() and int(label) == int(groups[-1][-1]) + 1:
                groups[-1].append(label)
            else:
                groups.append([label])
        scope = ', '.join(g[0] if len(g) == 1 else g[0] + '–' + g[-1] for g in groups)
        reference = f"SB {ROMAN[int(record['chapter'])-1]} · {scope}" if refs else 'Supplied reading · ' + scope
        result[key] = dict(chapter=int(record['chapter']), unit=int(record['unit']),
            reference=reference,
            lines=selected, missing=missing,
            note='The retained Akkadian covers only part of this English passage.'
                 if record.get('pairing_status') in ('partial-original-span', 'partial') else '')
    return result


def lua(value):
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, int):
        return str(value)
    if isinstance(value, str):
        # JSON string escapes are also Lua escapes for these UTF-8 source data.
        return json.dumps(value, ensure_ascii=False).replace('\\/', '/')
    if isinstance(value, list):
        return '{' + ','.join(map(lua, value)) + '}'
    if isinstance(value, dict):
        return '{' + ','.join('[' + lua(k) + ']=' + lua(v) for k, v in value.items()) + '}'
    raise TypeError(type(value))


def check(root=ROOT):
    data = passages(root)
    seen = []
    commentary = 0
    for path in sorted((root / 'tex/01-gilgamesh').glob('*.tex')):
        text = path.read_text()
        for number, args in enumerate(parse(text), 1):
            ref, english, notes = [text[a:b] for a, b in args]
            key = f'{path.stem}:{number}'
            if ref.strip() != key:
                raise ValueError('Verse anchor differs from passage: ' + key)
            if not english.strip():
                raise ValueError('Empty George translation: ' + key)
            seen.append(key)
            commentary += bool(notes.strip())
    if seen != list(data):
        raise ValueError('Chapter TeX and corpus passage order disagree')
    counts = Counter(w['spelling'] for p in data.values() for line in p['lines'] for w in line['words'])
    print(f'{len(data)} passages, 12 tablets, {commentary} authored commentary blocks; {dict(counts)}')
    return data


def check_pdf(build):
    log = (build / 'master.log').read_text()
    errors = [line for line in log.splitlines() if re.search(
        r'Missing character:|Overfull \\[hv]box|undefined references|multiply defined|Rerun to get|Rerun LaTeX|Label\(s\) may have changed', line)]
    if errors:
        raise ValueError('PDF typography/reference checks failed:\n' + '\n'.join(errors[:30]))
    text = subprocess.check_output(['pdftotext', str(build / 'master.pdf'), '-'], text=True)
    labels = [int(n) for n in re.findall(r'GEORGE TRANSLATION (\d+) OF 566', log)]
    if len(labels) != 566 or labels != list(range(1, 567)):
        raise ValueError('PDF does not contain all 566 George translations')
    if 'ša' not in text or not re.search(r'nag\s*-\s*ba', text) or not any(0x12000 <= ord(c) <= 0x1254F for c in text):
        raise ValueError('PDF does not preserve selectable Akkadian and cuneiform')
    print('PDF checked: all 566 translations; selectable scripts; no missing glyphs, overflow, or unsettled references.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['prepare', 'check', 'check-pdf'])
    parser.add_argument('--output', type=Path, default=ROOT / 'build/verses.lua')
    parser.add_argument('--build', type=Path, default=ROOT / 'build')
    args = parser.parse_args()
    if args.command == 'check-pdf':
        check_pdf(args.build)
    elif args.command == 'check':
        check()
    else:
        data = check()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text('-- Generated by bin/interlinear.py; edit the source data.\nreturn ' + lua(data) + '\n')


if __name__ == '__main__':
    main()
