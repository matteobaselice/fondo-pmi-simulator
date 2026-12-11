import unittest
from dataclasses import replace
from model import BASE, PRESETS, calculate, van, grid

class TestPaper(unittest.TestCase):
    def test_base(self):
        m=calculate(BASE)
        for k,v in dict(EL=14.4,CF=16.262,K=7.019,additional=600,payout=24,recovery=9.6).items():
            self.assertAlmostEqual(m[k],v,places=3,msg=k)
        self.assertAlmostEqual(m['threshold']*100,.341,places=3)
        self.assertAlmostEqual(van(BASE,m['threshold']),0,places=10)
    def test_table_12(self):
        expected=[(2.710,.341),(5.421,.681),(1.807,.227),(10.841,1.362),(2.710,.583),(49.247,4.010)]
        for p,(cf,v) in zip(PRESETS.values(),expected):
            m=calculate(p)
            self.assertAlmostEqual(100*m['fiscal_ratio'],cf,places=3)
            self.assertAlmostEqual(100*m['threshold'],v,places=3)
    def test_figure(self):
        expected=[[.562,.281,.187],[.681,.341,.227],[.880,.440,.293]]
        for i,d in enumerate((.02,.05,.10)):
            for j,a in enumerate((.3,.6,.9)):
                self.assertAlmostEqual(calculate(replace(BASE,d=d,alpha=a))['threshold']*100,expected[i][j],places=3)
    def test_grids(self):
        for ext,n,lo,hi in [(False,729,.111,2.342),(True,11664,.056,13.533)]:
            vals=[100*m['threshold'] for p,m in grid(ext)]
            self.assertEqual(len(vals),n)
            self.assertAlmostEqual(min(vals),lo,places=3)
            self.assertAlmostEqual(max(vals),hi,places=3)
    def test_coverage(self):
        a=calculate(replace(BASE,g=.5)); b=calculate(BASE); c=calculate(replace(BASE,d=.2,rho=.2))
        self.assertAlmostEqual(a['CF'],11.131,places=3)
        self.assertAlmostEqual(60*b['CF']/a['CF'],87.7,places=1)
        self.assertAlmostEqual(60*b['K']/a['K'],67.4,places=1)
        self.assertAlmostEqual(60*c['CF']/a['CF'],398.19,places=2)
        self.assertAlmostEqual(60*c['K']/a['K'],150.35,places=2)
    def test_domain(self):
        for p in (replace(BASE,alpha=0),replace(BASE,s=1),replace(BASE,L=0)):
            with self.assertRaises(ValueError): calculate(p)
        self.assertEqual(calculate(replace(BASE,r=0))['factor'],5)

if __name__=='__main__': unittest.main()
