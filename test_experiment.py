import itertools
import unittest
import numpy as np
from experiment import population, constrained, top, make_survey

class TestAllocation(unittest.TestCase):
    def test_population(self):
        d=population(1000,np.random.default_rng(42))
        self.assertTrue(d.p0.between(0,1).all() and d.p1.between(0,1).all())
        self.assertTrue(np.allclose(d.p1-d.p0,d.tau))
        self.assertTrue(.43<d.treatment.mean()<.57)
    def test_exact_constrained_optimum(self):
        score=np.array([.4,.1,.7,.2,.3,.5]); g=np.array([0,0,0,1,1,1]); k=2
        idx=constrained(score,g,k,0)
        candidates=[c for c in itertools.combinations(range(6),k) if sum(g[list(c)])==1]
        self.assertAlmostEqual(score[idx].sum(),max(score[list(c)].sum() for c in candidates))
    def test_budget_and_parity(self):
        rng=np.random.default_rng(7); g=rng.binomial(1,.4,1000); score=rng.normal(size=1000)
        idx=constrained(score,g,200,.005); a=np.isin(np.arange(1000),idx)
        self.assertEqual(len(set(idx)),200)
        self.assertLessEqual(abs(a[g==0].mean()-a[g==1].mean()),.005+1e-12)
        self.assertLessEqual(score[idx].sum(),score[top(score,200)].sum()+1e-10)
    def test_synthetic_survey(self):
        d,c,b=make_survey()
        self.assertTrue(d.synthetic.all()); self.assertTrue((c>0).all()); self.assertTrue(abs(b)<.2)
        self.assertTrue((d.left_benefit<=d.left_need).all() and (d.right_benefit<=d.right_need).all())

if __name__=='__main__': unittest.main()
