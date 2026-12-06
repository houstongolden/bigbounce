"""Dense two-subgrid first-point response of the released survey mask."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from mpi4py import MPI
from pypower import CatalogMesh

from confirm_sgc_low import NATIVE_SHA256, bind_inputs, bind_lrg, read_selection
from explain_wrap import released_pair
from lrg_qso_catalog_injection import WAVES, mesh_at_objects
from lrg_qso_gaussian_injection import BOX, forward, geometry, measure_grid
from lrg_qso_native import fft_catalog
from paired_fits_intake import ROLES
from test_weighted_interlace import FourierStencil

TOL = 1e-10
REGION = 'SGC_low_96'


class DenseOperator:
    def __init__(self,size):
        self.n = size
        self.h = BOX/size
        _,self.compensation,self.valid,self.old_angular,self.shell,self.counts,self.k_mean = geometry(size)
        f = np.fft.fftfreq(size)
        g = np.fft.rfftfreq(size)
        self.indices = np.ix_(*(np.arange(size)-size/2 for _ in range(3)))
        self.theta = np.ix_(2*np.pi*f,2*np.pi*f,2*np.pi*g)
        norm = np.sqrt(sum(axis**2 for axis in self.theta))
        unit = [np.divide(axis,norm,out=np.zeros_like(norm),where=norm>0)
                for axis in self.theta]
        self.angular_k = [(i,j,(1 if i==j else 2)*unit[i]*unit[j])
                          for i in range(3) for j in range(i,3)]

    def fields(self,positions,weights,origin):
        a0 = a2 = 0.
        for shift in (0.,-.5):
            center = np.asarray(origin)+shift
            assert np.max(abs(positions-self.h*center)) < BOX/2-2*self.h
            samples = CatalogMesh(data_positions=positions,data_weights=weights,
                                  position_type='pos',boxsize=BOX,nmesh=self.n,
                                  boxcenter=self.h*center,resampler='tsc',
                                  interlacing=0).to_mesh(compensate=False).value
            coords = [axis+offset for axis,offset in zip(self.indices,center)]
            norm = np.sqrt(sum(axis**2 for axis in coords))
            occupied_origin = norm==0
            assert np.max(abs(samples[occupied_origin]),initial=0.) < 1e-12
            unit = [np.divide(axis,norm,out=np.zeros_like(norm),where=norm>0)
                    for axis in coords]
            faze = np.exp(-1j*sum(k*x for k,x in zip(self.theta,center)))
            base = forward(samples)
            tensor = sum(angular*forward(samples*unit[i]*unit[j])
                         for i,j,angular in self.angular_k)
            a0 += faze*base/2
            a2 += faze*2.5*(3*tensor-base)/2
        return a0,a2

    def measure(self,positions,weights,norm,origin=(0,0,0)):
        a,b = [self.fields(x,w,origin) for x,w in zip(positions,weights)]
        return np.array([
            [self.shell(left[ell]*right[0].conj()*self.compensation)
             for ell in (0,1)] for left,right in ((a,b),(b,a))])/norm

    def native(self,positions,weights,norm):
        masks = [mesh_at_objects(x,w,self.n).to_mesh().value.copy()
                 for x,w in zip(positions,weights)]
        right = [np.fft.irfftn(forward(mask)*self.compensation,
                              s=(self.n,)*3,axes=(0,1,2)) for mask in masks]
        return np.array([measure_grid(masks[i],right[1-i],self.valid,
                                      self.old_angular,self.shell,norm) for i in range(2)])


def relative(baseline,comparison):
    return np.max(abs(baseline-comparison),axis=-1)/np.max(abs(baseline),axis=-1)


def case(op, positions, data_weights, norm, pair):
    weights = [np.array([1.,0.]) for _ in pair]
    with_stub = [np.vstack((point,[13.,17.,19.])) for point in pair]
    sparse = FourierStencil(op.n).powers(*pair)
    sparse = sparse[[[0,1],[0,2]]]
    check = relative(sparse,op.measure(with_stub,weights,1.))
    assert check.max() < TOL
    phased_reference = {}
    results = []
    for wave in WAVES:
        theta = [position @ (2*np.pi*np.array(wave)/BOX) for position in positions]
        by_phase = []
        old_by_phase = []
        integer_by_phase = []
        half_by_phase = []
        for function in (np.cos,np.sin):
            injected = [weight*function(angle) for weight,angle in zip(data_weights,theta)]
            by_phase.append(op.measure(positions,injected,norm))
            old_by_phase.append(op.native(positions,injected,norm))
            if wave == WAVES[-1]:
                integer_by_phase.append(op.measure(positions,injected,norm,(1,-1,1)))
                half_by_phase.append(op.measure(positions,injected,norm,(.5,.5,.5)))
        phased_reference[wave] = (theta,by_phase)
        new,old = np.sum(by_phase,axis=0),np.sum(old_by_phase,axis=0)
        alignment = relative(old,new)
        assert alignment[:,0].max() < TOL
        reversal = relative(new[0,:1],new[1,:1])[0]
        assert reversal < TOL
        record = {'wave':wave,'candidate':new.tolist(),'native':old.tolist(),
                  'peak_relative_difference':alignment.tolist(),
                  'candidate_monopole_reversal_peak_relative':float(reversal)}
        if integer_by_phase:
            for name,curves in (('integer',integer_by_phase),('diagonal',half_by_phase)):
                difference = relative(new,np.sum(curves,axis=0))
                assert difference.max() < TOL
                record[name+'_origin_peak_relative_difference'] = difference.tolist()
        results.append(record)
        print(op.n,wave,'max quad difference',alignment[:,1].max(),flush=True)
    closure = None
    if op.n == 96:
        low,high = [phased_reference[k] for k in (WAVES[0],WAVES[-1])]
        pieces = []
        for i,function in enumerate((np.cos,np.sin)):
            theta_low,theta_high = low[0],high[0]
            combined = []
            for sign in (1,-1):
                weights = [w*(function(a)+sign*function(b))
                           for w,a,b in zip(data_weights,theta_low,theta_high)]
                combined.append(op.measure(positions,weights,norm))
            diff = relative(low[1][i]+high[1][i],np.mean(combined,axis=0))
            assert diff.max() < TOL
            pieces.append(diff.tolist())
        closure = pieces
    return {'sparse_pair_peak_relative_difference':check.tolist(),
            'two_wave_power_closure_by_phase_order_ell':closure,'waves':results}


def main(catalogue, out):
    assert MPI.COMM_WORLD.size == 1
    raw = (catalogue/'lrg-qso-native-results.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == NATIVE_SHA256
    frozen = json.loads(raw)['regions'][REGION]['spectra']
    norm = frozen['qso_lrg']['normalization']
    assert norm == frozen['lrg_qso']['normalization']
    _,qso = bind_inputs(catalogue)
    _,lrg = bind_lrg(catalogue,catalogue/'mock1-lrg-official.json')
    regions = [{role:read_selection(paths['SGC'][role])['low'] for role in ROLES}
               for paths in (qso,lrg)]
    matched = [fft_catalog(region) for region in regions]
    positions = [sample[2] for sample in matched]
    data_weights = [sample[3]*(sample[1].sum()/sample[3].sum()) for sample in matched]
    pair = released_pair(catalogue)
    output = {}
    for size in (96,128):
        collector = DenseOperator(size)
        np.testing.assert_array_equal(collector.counts,frozen['qso_lrg']['mode_counts'])
        np.testing.assert_allclose(collector.k_mean,frozen['qso_lrg']['k'],rtol=1e-12)
        output[size] = case(collector,positions,data_weights,norm,pair)
    payload = {'scope':'released mock-1 SGC low full random support; four deterministic injection columns',
               'native_receipt_sha256':NATIVE_SHA256,'fixed_96_normalization':norm,
               'random_object_counts':[len(p) for p in positions],
               'shell_k':collector.k_mean.tolist(),'order':['qso_lrg','lrg_qso'],
               'multipoles':[0,2],'regions':output}
    with out.open('x') as stream:
        json.dump(payload,stream,indent=2,allow_nan=False)
        stream.write('\n')


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
