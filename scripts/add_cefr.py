#!/usr/bin/env python3
"""为 exam-data-ielts.js / exam-data-toefl.js 的词条追加 cefr 字段(A1-C2,无匹配为 "")。

数据源(按权威性优先,同词取最低等级):
  1. data/oxford-5000-cefr.json   Oxford 5000 官方词表 A1-C1
     https://raw.githubusercontent.com/tyypgzl/Oxford-5000-words/main/full-word.json
  2. data/cefrj-vocab.csv         CEFR-J 词表 A1-B2
  3. data/cefr-dataset-words.csv + data/cefr-dataset-word_pos.csv
     Words-CEFR-Dataset (ML 推导) A1-C2,补充 C2 与长尾词
     https://github.com/Maximax67/Words-CEFR-Dataset
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'


def lowest(table, word, level):
    if level and (word not in table or level < table[word]):
        table[word] = level


def load_sources():
    oxford = {}
    for entry in json.loads((DATA / 'oxford-5000-cefr.json').read_text()):
        lowest(oxford, entry['value']['word'].lower().strip(), entry['value'].get('level', '').strip())

    cefrj = {}
    with open(DATA / 'cefrj-vocab.csv') as f:
        for row in csv.DictReader(f):
            for w in re.split(r'/', row['headword']):
                lowest(cefrj, w.lower().strip(), row['CEFR'].strip())

    id2word = {}
    with open(DATA / 'cefr-dataset-words.csv') as f:
        for row in csv.reader(f):
            if row[0] != 'word_id':
                id2word[row[0]] = row[1].lower()
    levelmap = {'1': 'A1', '2': 'A2', '3': 'B1', '4': 'B2', '5': 'C1', '6': 'C2'}
    ml = {}
    with open(DATA / 'cefr-dataset-word_pos.csv') as f:
        for row in csv.reader(f):
            if row[0] != 'word_pos_id':
                lowest(ml, id2word.get(row[1], ''), levelmap.get(row[5], ''))
    return oxford, cefrj, ml


def annotate(path, sources):
    txt = path.read_text()
    start = txt.index('[')
    vocab, end = json.JSONDecoder().raw_decode(txt, start)
    stats = Counter()
    for entry in vocab:
        w = entry['word'].lower().strip()
        level = next((src[w] for src in sources if w in src), '')
        entry['cefr'] = level
        stats[level or 'unrated'] += 1
    path.write_text(txt[:start] + json.dumps(vocab, ensure_ascii=False) + txt[end:])
    print(f'{path.name}: {len(vocab)} 词', dict(sorted(stats.items())))


if __name__ == '__main__':
    sources = load_sources()
    for name in ('exam-data-ielts.js', 'exam-data-toefl.js'):
        annotate(ROOT / name, sources)
