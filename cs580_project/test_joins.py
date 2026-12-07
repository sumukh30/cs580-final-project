import unittest,random,itertools
from joins import *

def oracle(rs,schemas):
    n=max(max(s) for s in schemas)+1
    return {p for p in itertools.product(range(3),repeat=n) if all((p[a],p[b]) in r for (a,b),r in zip(schemas,rs))}
class Tests(unittest.TestCase):
    def test_hash(self):
        self.assertEqual(set(hash_join({(1,2),(3,2),(4,9)},{(2,5),(2,6)})),{(1,2,5),(1,2,6),(3,2,5),(3,2,6)})
    def test_chain(self):
        rng=random.Random(42)
        for k in range(1,6):
            for _ in range(20):
                rs=[{p for p in itertools.product(range(3),repeat=2) if rng.random()<.4} for _ in range(k)]
                expected=oracle(rs,[(i,i+1) for i in range(k)])
                for fn in (reduced_chain,sequential): self.assertEqual(set(fn(rs)),expected)
    def test_triangle_tail(self):
        rng=random.Random(12)
        for _ in range(12):
            rs=[{p for p in itertools.product(range(3),repeat=2) if rng.random()<.55} for _ in SCHEMAS]
            expected=oracle(rs,SCHEMAS)
            for fn in (generic_join,ghw,fhw): self.assertEqual(set(fn(rs)),expected)
    def test_selective(self):
        rs=[{(i,0) for i in range(20)},{(0,i) for i in range(20)},{(0,1)},{(1,2)}]
        sizes=[]; self.assertEqual(set(sequential(rs,sizes)),set(reduced_chain(rs))); self.assertEqual(sizes,[400,20,20])
if __name__=='__main__': unittest.main()
