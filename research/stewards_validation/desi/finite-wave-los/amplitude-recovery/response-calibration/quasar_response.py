"""Re-express the frozen injection using three published TNG selection means."""
from hashlib import sha256
from io import BytesIO
import json
import math
from statistics import fmean
import tarfile
from urllib.request import urlopen

record = "https://zenodo.org/api/records/18469267"
inputs = ("https://raw.githubusercontent.com/houstongolden/bigbounce/"
          "92ba7cad491eaceee1fc6d716437188b106774ba/research/stewards_validation/"
          "desi/finite-wave-los/amplitude-recovery/input.json")


def fetch(url):
    with urlopen(url, timeout=30) as response:
        return response.read()


def check():
    metadata = next(f for f in json.loads(fetch(record))["files"] if f["key"] == "data_figures.tar")
    raw = fetch(metadata["links"]["self"])
    reference = fetch(inputs)
    assert sha256(raw).hexdigest() == "972325e1c5cc70137455fa741cd1063011eac58ece4396a99a09334fd36e2848"
    assert sha256(reference).hexdigest() == "0f69e8210d06542483e9139fca99645a66fed88bbfe75b0f98748e4400f0c855"
    model = json.loads(reference)
    assert math.isclose(model["bphi"], 2*1.686*(model["b"]-1.6))
    product = 100*model["bphi"]
    cases = []
    with tarfile.open(fileobj=BytesIO(raw), mode="r:*") as archive:
        for replaced in (0.14, 0.21, 0.34):
            member = f"zenodo/fig_2_r{replaced:.2f}.txt"
            data = archive.extractfile(member).read()
            rows = [tuple(map(float, line.split())) for line in data.splitlines()]
            assert len(rows) == 258 and all(len(r) == 2 for r in rows)
            p = fmean(r[1] for r in rows)
            response = 2*1.686*(model["b"]-p)
            cases.append(dict(replaced=replaced, hosts=len(rows), member_sha256=sha256(data).hexdigest(),
                              mean_p=p, assumed_bphi=response, amplitude_at_fixed_product=product/response))
    return dict(tracer_bias=model["b"], effective_redshift=model["z"], reference_p=1.6,
                reference_bphi=model["bphi"], reference_amplitude=100, fixed_product=product,
                delta_collapse=1.686, cases=cases)


if __name__ == "__main__":
    print(json.dumps(check(),indent=2))
