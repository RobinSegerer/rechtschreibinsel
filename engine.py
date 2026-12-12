"""Aufgabenpool und Spiellogik ohne externe Abhängigkeiten."""
from pathlib import Path
import random
import re
from collections import Counter

ROUND_SIZE = 20
LEVELS = {1: 'Entdecker', 2: 'Abenteurer', 3: 'Wortprofi'}
NOTES = {
    "Doppelkonsonanten": "Achte auf die Konsonanten: Nach einem kurzen betonten Vokal stehen häufig zwei Konsonanten. Bei k und z schreibt man oft ck und tz.",
    "ie oder i": "Ein langes i schreibt man häufig ie. Einige Wörter werden jedoch mit i geschrieben – diese kannst du dir als Merkwörter einprägen.",
    "Sch, ch, sp und st": "Achte auf die Buchstabengruppe. Am Wortanfang schreibt man häufig sp oder st, auch wenn man sch hört.",
    "Umlaute und Zwielaute": "Achte besonders auf ä, ö, ü, au, äu, eu und ei.",
    "Endlaute": "Verlängern kann helfen: Hund – Hunde, Berg – Berge. So hörst du den letzten Laut besser.",
    "Dehnungs-h und lange Vokale": "Lange Vokale schreibt man manchmal mit h oder einem Doppelvokal. Nicht jedes lange Wort braucht ein h.",
    "Umlaute und Wortfamilien": "Suche nach einem verwandten Wort: Baum – Bäume. Wortfamilien können dir beim Schreiben helfen.",
    "Vor- und Nachsilben": "Achte auf häufige Wortbausteine wie ver-, vor-, -nis, -schaft und -heit.",
    "Anspruchsvolle Wörter": "Sprich das Wort langsam in Silben und merke dir die schwierige Stelle.",
    "Wörter mit schwierigen Silben": "Zerlege das Wort in kleinere Wortbausteine und achte auf die schwierige Stelle.",
    "Gross- und Kleinschreibung / Wortwahl im Satz": "Lies den ganzen Satz. Nomen und nominalisierte Verben schreibt man gross; bei ähnlich klingenden Wörtern hilft die Bedeutung.",
    "s oder ss": "In der Schweizer Rechtschreibung verwendet man ss statt ß. Achte darauf, ob ein Wort mit s oder ss geschrieben wird."
}

def load_items(path=None):
    path = Path(path) if path else Path(__file__).with_name('aufgaben.txt')
    items, seen = [], set()
    level, category = None, None
    for lineno, raw in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        raw = raw.strip()
        if not raw or raw.startswith('#'):
            continue
        if raw.startswith('@'):
            level, category = raw[1:].split('|', 1)
            level = int(level)
            assert level in LEVELS and category in NOTES, (lineno, raw)
            continue
        parts = [p.strip() for p in raw.split('|')]
        assert len(parts) in (3, 4), (lineno, raw)
        correct, *wrong = parts[:3]
        sentence = parts[3] if len(parts) == 4 else ''
        assert not sentence or sentence.count('___') == 1, (lineno, raw)
        key = (correct, sentence)
        if key in seen:
            continue
        seen.add(key)
        # Keine allzu offensichtlichen Tippfehler mit Leerzeichen oder dreifachen Buchstaben.
        wrong = list(dict.fromkeys(w for w in wrong if w and w != correct and not re.search(r'\s|(.)\1\1', w)))
        if not wrong:
            raise ValueError(f'Keine brauchbare falsche Lösung in Zeile {lineno}: {raw}')
        items.append(dict(id=f'w{lineno:04}', level=level, category=category, correct=correct,
                          wrong=wrong, sentence=sentence))
    return items

def select_round(items, level, seen, rng=None, size=ROUND_SIZE, pending=None):
    """Fehler zuerst (auch bei Stufenwechsel), danach möglichst neue Aufgaben."""
    rng = rng or random.Random()
    pool = [q for q in items if level == 0 or q['level'] == level]
    if len(pool) < size:
        raise ValueError('Zu wenige Aufgaben für diese Auswahl.')
    by_id = {q['id']: q for q in items}
    selected = [by_id[k] for k in dict.fromkeys(pending or []) if k in by_id][:size]
    selected_ids = {q['id'] for q in selected}
    fresh = [q for q in pool if q['id'] not in seen and q['id'] not in selected_ids]
    selected += rng.sample(fresh, min(size - len(selected), len(fresh)))
    if len(selected) < size:
        selected_ids = {q['id'] for q in selected}
        seen = set(seen) - {q['id'] for q in pool}
        selected += rng.sample([q for q in pool if q['id'] not in selected_ids], size-len(selected))
    rng.shuffle(selected)
    result = []
    for q in selected:
        # Zwei Optionen bei leichten Wörtern, bis zu drei bei höheren Stufen.
        opts = [q['correct']] + (rng.sample(q['wrong'], 1) if q['level'] == 1 else q['wrong'])
        rng.shuffle(opts)
        result.append({**q, 'options': opts})
    return result, set(seen) | {q['id'] for q in selected}


def record_answer(pending, item, option):
    """Richtige Antwort entfernt den Fehler, falsche reiht ihn hinten ein."""
    result = [k for k in pending if k != item['id']]
    if option != item['correct']:
        result.append(item['id'])
    return result


def score(answers):
    return sum(a['chosen'] == a['correct'] for a in answers)


def stats(items):
    return Counter(q['level'] for q in items)
