import numpy as np
import unittest

from omission import fit,predict
from sensitivity import estimate,score,transform


class Sensitivity(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(59)
        self.x = rng.standard_normal((20,2,4))
        self.w = np.full((20,1,1),.05)
        self.z = self.x + .25

    def test_removed_field_has_no_effect(self):
        idx = [0,1,3]
        a = estimate((self.x,self.w),(self.z,self.w),idx,False)
        b = fit((self.x[...,idx],self.w),(self.z[...,idx],self.w))
        q = self.z[0].copy()
        q[:,2] = 100
        np.testing.assert_allclose(score(a,q),predict(b,q[...,idx]))

    def test_whitening(self):
        idx,mat,_ = estimate((self.x,self.w),(self.z,self.w),[0,1,3],True)
        for i in [0,1]:
            cov = np.cov(self.x[:,i,:][:,idx],rowvar=False,bias=True)
            reg = cov*.9+np.diag(np.diag(cov))*.1
            np.testing.assert_allclose(mat[i].T@reg@mat[i],np.eye(3),atol=1e-10)

    def test_constant_band(self):
        z = np.zeros_like(self.x)
        idx,mat,_ = estimate((z,self.w),(z,self.w),[0,1,3],True)
        np.testing.assert_array_equal(transform(z,idx,mat),np.zeros((20,2,3)))


if __name__=="__main__":
    unittest.main()
