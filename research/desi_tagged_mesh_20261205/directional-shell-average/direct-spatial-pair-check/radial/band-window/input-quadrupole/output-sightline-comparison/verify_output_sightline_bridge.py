"""Verify the current assignment-cell combination against earlier ordered outputs."""
import json
from hashlib import sha256
from math import sqrt
from pathlib import Path
from statistics import mean, stdev

import numpy as np

lane=Path(__file__).resolve().parent
names=['band-profile.json','input-p2-sightline.json','input-p2-control-1.json']
monopole,sightline,controls=(json.loads((lane/n).read_text()) for n in names)
profile=json.loads((lane/'output-p2-sightline.json').read_text())
assert sha256((lane/names[1]).read_bytes()).hexdigest()==profile['prior_input_sightline_sha256']
assert sha256((lane/names[2]).read_bytes()).hexdigest()==profile['control_hashes'][4]
peaks=controls['fixed_reference_peaks']
assert profile['fixed_common_peak']==peaks[1]
ratio=peaks[2]/peaks[1]
reference_0=np.array(monopole['shared_batch_estimates'])
reference_2=np.array(sightline['shared_component_batches'])
reference_2=reference_2[:,:,0]+reference_2[:,:,1]
here=np.array(profile['shared_component_batches'])
checks=[]
for b,base in enumerate(profile['input_band_ids']):
    for j,i in enumerate(profile['out_indices']):
        for inp in range(2):
            source=reference_0[:,base,:,i] if inp==0 else reference_2[:,b,:,i]
            expected=(source[:,1]+ratio*source[:,2])/2
            observed=here[:,b,inp,0,j]
            error=sqrt(stdev(expected)**2/len(expected)+stdev(observed)**2/len(observed))
            discrepancy=abs(mean(expected)-mean(observed))/error
            checks.append({'band':b,'input':inp,'output_bin_index':i,
                           'older_ordered_then_combined':mean(expected),'new_assignment_combined':mean(observed),
                           'difference_in_combined_mc_se':discrepancy})
record={'fresh_seeds':True,'fixed_lr_to_qso_peak_scale':ratio,
        'max_difference_in_combined_mc_se':max(row['difference_in_combined_mc_se'] for row in checks),
        'checks':checks}
print(json.dumps(record,indent=2,allow_nan=False))
