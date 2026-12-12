import unittest
import random
from pathlib import Path
import xml.etree.ElementTree as ET
from engine import load_items, select_round, record_answer, score, stats, ROUND_SIZE

class TestEngine(unittest.TestCase):
    def setUp(self): self.items=load_items()
    def test_corpus(self):
        self.assertGreaterEqual(len(self.items),450)
        self.assertEqual(len({q['id'] for q in self.items}),len(self.items))
        for q in self.items:
            self.assertNotIn(q['correct'],q['wrong'])
            self.assertTrue(q['wrong'])
            self.assertNotIn('ß',q['correct'])
            self.assertTrue(not q['sentence'] or q['sentence'].count('___')==1)
        self.assertTrue(all(v>=100 for v in stats(self.items).values()))
    def test_review_corrections(self):
        by_id = {q['id']: q for q in self.items}
        self.assertEqual(len(by_id), 978)
        self.assertEqual(by_id['w0447']['correct'], 'Bestes')
        self.assertEqual(by_id['w0447']['wrong'], ['bestes'])
        self.assertEqual(by_id['w0059']['category'], 'Umlaute und Zwielaute')
        self.assertEqual(by_id['w0297']['category'], 'v oder f')
        self.assertEqual(by_id['w0318']['category'], 'Wörter mit schwierigen Silben')
        for key in ('w0107', 'w0192', 'w0230', 'w0452'):
            self.assertIn('___', by_id[key]['sentence'])
    def test_extension(self):
        self.assertEqual(dict(stats(self.items)), {1: 204, 2: 388, 3: 126, 4: 260})
        by_id = {q['id']: q for q in self.items}
        self.assertEqual(by_id['w0763']['correct'], 'atmosphärisch')
        self.assertEqual(by_id['w0845']['correct'], 'konsequenterweise')
        self.assertEqual(by_id['w0960']['sentence'], 'Das kommt mir gerade ___.')
        rnd, _ = select_round(self.items, 4, set(), random.Random(42))
        self.assertEqual(len(rnd), ROUND_SIZE)
        self.assertTrue(all(q['level'] == 4 for q in rnd))
    def test_rounds(self):
        for level in range(5):
            seen=set(); rng=random.Random(42)
            pool_size = sum(level == 0 or q['level'] == level for q in self.items)
            for _ in range(min(5, pool_size // ROUND_SIZE)):
                rnd,new=select_round(self.items,level,seen,rng)
                ids={q['id'] for q in rnd}
                self.assertEqual(len(ids), ROUND_SIZE)
                self.assertFalse(ids & seen)
                self.assertTrue(ids<=new)
                for q in rnd:
                    self.assertEqual(q['options'].count(q['correct']),1)
                    self.assertTrue(2<=len(q['options'])<=3)
                    self.assertTrue(level==0 or q['level']==level)
                seen=new
    def test_exhaustion(self):
        seen={q['id'] for q in self.items}
        rnd,new=select_round(self.items,1,seen,random.Random(12))
        self.assertEqual(len({q['id'] for q in rnd}), ROUND_SIZE)
        self.assertTrue(all(q['id'] in new for q in self.items if q['level']!=1))
    def test_repeat_errors(self):
        rng = random.Random(42)
        rnd, seen = select_round(self.items, 1, set(), rng)
        pending = []
        for q in rnd[:5]:
            pending = record_answer(pending, q, q['wrong'][0])
        again, seen = select_round(self.items, 1, seen, rng, pending=pending)
        ids = {q['id'] for q in again}
        self.assertEqual(len(ids), ROUND_SIZE)
        self.assertTrue(set(pending) <= ids)
        pending = record_answer(pending, rnd[0], rnd[0]['correct'])
        pending = record_answer(pending, rnd[1], rnd[1]['wrong'][0])
        switched, _ = select_round(self.items, 2, seen, rng, pending=pending)
        self.assertTrue(set(pending) <= {q['id'] for q in switched})
        self.assertNotIn(rnd[0]['id'], {q['id'] for q in switched})
    def test_all_wrong(self):
        rnd, seen = select_round(self.items, 1, set(), random.Random(1))
        pending = [q['id'] for q in rnd]
        again, _ = select_round(self.items, 1, seen, random.Random(2), pending=pending)
        self.assertEqual({q['id'] for q in again}, set(pending))
    def test_score(self):
        self.assertEqual(score([{'chosen':'a','correct':'a'},{'chosen':'a','correct':'b'}]),1)
    def test_svg_steps(self):
        root=ET.parse(Path(__file__).with_name('insel.svg')).getroot()
        self.assertEqual([int(e.attrib['data-step']) for e in root.iter() if 'data-step' in e.attrib],list(range(1, ROUND_SIZE + 1)))

if __name__=='__main__': unittest.main()
