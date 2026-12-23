import unittest
from run import paired,flow,experiment
import numpy as np
class Checks(unittest.TestCase):
 def test_gap(self):
    a=np.random.default_rng(4).normal(size=(50,3))
    mask=np.ones(49,bool); mask[0]=False
    q=flow(a,0,2,mask)
    a[0]=1e6
    np.testing.assert_allclose(q,flow(a,0,2,mask))
 def test_offset(self):
    self.assertEqual(paired([1,2,3],[2,3,4]),(-1.,0.,0.))
 def test_cancellation(self):
    q=experiment(.6,.5)
    self.assertEqual(q['S'],.25)
    self.assertAlmostEqual(q['T_hat'],0,delta=.003)
 def test_sign(self):
    a,b=experiment(.6,0),experiment(.6,.75)
    self.assertGreater(a['T_hat'],0)
    self.assertLess(b['T_hat'],0)
    self.assertAlmostEqual(a['var_D'],b['var_D'])
 def test_singular(self):
    with self.assertRaises(ValueError):flow(np.ones((10,2)),0,1,np.ones(9,bool))
