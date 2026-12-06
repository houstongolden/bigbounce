"""Compare the projection with a simultaneous whitened GLS fit and injections."""
import json
import unittest
import numpy as np
from profile_bias import profile_bias


class ProfilingTest(unittest.TestCase):
    def test_seeded_colored_covariances(self):
        rng = np.random.default_rng(642026)
        worst = 0.
        for _ in range(96):
            a = rng.normal(size=(15, 15))
            c = a @ a.T + np.eye(15)*.9
            m = rng.normal(size=(15, 4))
            g, n = m[:, 0], m[:, 1:]
            delta = rng.normal(size=15)
            l = np.linalg.cholesky(c)
            w = np.linalg.solve(l,m)
            fit = np.linalg.lstsq(w,np.linalg.solve(l,delta),rcond=None)[0]
            sd = np.sqrt(np.linalg.solve(w.T@w,np.eye(4))[0,0])
            result = profile_bias(c,g,n,delta)
            worst = max(worst, abs(result["parameter_shift"]-fit[0]), abs(result["parameter_sigma_fixed_covariance"]-sd))
            assert worst < 3e-13
            noise = rng.normal(size=15)
            base_fit = np.linalg.lstsq(w,noise,rcond=None)[0][0]
            paired_fit = np.linalg.lstsq(w,noise+np.linalg.solve(l,delta),rcond=None)[0][0]
            self.assertAlmostEqual(paired_fit-base_fit,result["parameter_shift"],places=12)
            for truth in (-.75,0.,.5):
                exact = profile_bias(c,g,n,m@np.r_[truth,.33,-.44,1.25])
                self.assertAlmostEqual(exact["parameter_shift"],truth,places=12)
            self.assertLessEqual(abs(result["standardized_shift"]),result["whitened_nuisance_residual_norm"]+1e-13)
            rescaled = profile_bias(c,g,n*[1e-7,1e3,5],delta)
            perm = rng.permutation(15)
            reordered = profile_bias(c[np.ix_(perm,perm)],g[perm],n[perm],delta[perm])
            self.assertAlmostEqual(result["parameter_shift"],rescaled["parameter_shift"],places=12)
            self.assertAlmostEqual(result["parameter_shift"],reordered["parameter_shift"],places=12)
        print(json.dumps({"cases":96,"paired_injections":288,"max_absolute_shift_or_sigma_discrepancy":worst}))

    def test_active_bound_can_reverse_the_linear_shift(self):
        from scipy.optimize import lsq_linear
        g, n = np.array([1.,1.]), np.array([[0.],[1.]])
        d = np.array([1.,-3.])
        forecast = profile_bias(np.eye(2),g,n,d)
        bounded = lsq_linear(np.column_stack((g,n)),d,bounds=([-np.inf,0],[np.inf,np.inf]))
        self.assertAlmostEqual(forecast["parameter_shift"],1)
        self.assertAlmostEqual(forecast["retained_target_information_fraction"],.5)
        self.assertAlmostEqual(bounded.x[0],-1)
        self.assertAlmostEqual(bounded.x[1],0)

    def test_rank_boundaries(self):
        eye = np.eye(4)
        result = profile_bias(eye,eye[:,0],np.column_stack((eye[:,1],eye[:,1])),eye[:,0])
        self.assertEqual(result["nuisance_rank"],1)
        self.assertAlmostEqual(profile_bias(eye,eye[:,0],np.empty((4,0)),eye[:,0])["parameter_shift"],1)
        with self.assertRaisesRegex(ValueError,"unidentifiable"):
            profile_bias(eye,eye[:,0],eye[:,:2],eye[:,3])
        with self.assertRaisesRegex(ValueError,"symmetric"):
            profile_bias(eye+np.triu(np.ones((4,4)),1),eye[:,0],eye[:,1:2],eye[:,3])
        with self.assertRaises(np.linalg.LinAlgError):
            profile_bias(eye-np.diag([2,0,0,0]),eye[:,0],eye[:,1:2],eye[:,3])


if __name__=="__main__":
    unittest.main(verbosity=2)
