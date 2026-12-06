"""Recompute the paired radial-curve response from archived raw shells."""
import json
import math
from pathlib import Path
from statistics import fmean, stdev, variance
import sys

ARMS = ("mock","dr1_fkp","dr1_counts")
PAIRS = (("dr1_fkp","mock"),("dr1_counts","dr1_fkp"))
TRACERS = ("QSO","LRG")


def total_variation(first, second):
    return .5 * sum(abs(a-b) for a,b in zip(first,second,strict=True))


def stats(columns):
    columns = list(columns)
    means = [fmean(col) for col in columns]
    rms = [math.sqrt(fmean(x*x for x in col)) for col in columns]
    se = [stdev(col)/math.sqrt(len(col)) for col in columns]
    return {"mean":means,"rms":rms,"se":se,"peak_rms_shell":rms.index(max(rms)),
            "peak_abs_mean_shell":max(range(len(means)),key=lambda i:abs(means[i]))}


def reduce(result):
    assert result["tracers"] == list(TRACERS)
    grids = result["edges"]
    assert len(grids) == 61 and grids[0] == .8 and grids[-1] == 1.1
    for cap in result["models"].values():
        assert len(cap) == 2
        for tracer in cap:
            for curve in tracer.values():
                assert len(curve) == 60 and all(x > 0 for x in curve)
                assert abs(sum(curve)-1) < 1e-12
    models = {
        cap:{tracer:{"dr1_fkp_minus_mock":total_variation(mass["dr1_fkp"],mass["mock"]),
                     "dr1_counts_minus_dr1_fkp":total_variation(mass["dr1_counts"],mass["dr1_fkp"])}
             for tracer,mass in zip(TRACERS,curves,strict=True)}
        for cap,curves in result["models"].items()
    }
    records = {}
    for region, raw in result["regions"].items():
        assert raw["baseline_error"] < 1e-9
        k, peak, draws = raw["k"],raw["baseline_peak"],raw["draws"]
        assert len(k) == 9 and len(draws) == 8 and peak>0
        hashes = [h for d in draws for h in d["uniform_sha256"]]
        assert len(set(hashes)) == len(hashes) == 16 and all(len(h)==64 for h in hashes)
        for d in draws:
            assert set(d["arm"]) == set(ARMS)
            for arm in ARMS:
                v=d["arm"][arm]
                assert len(v["both"])==9 and v["closure"]<1e-10
                terms=zip(v["both"],v["qso_only"],v["lrg_only"],v["interaction"],strict=True)
                assert all(abs(x-(q+l+i))/peak<1e-10 for x,q,l,i in terms)
                assert all(len(m)==60 and abs(sum(m)-1)<1e-12 for m in v["weighted_redshift_mass"])
        by_arm = {arm:[[100*v/peak for v in d["arm"][arm]["both"]] for d in draws] for arm in ARMS}
        arm_stats = {a:stats(zip(*v,strict=True)) for a,v in by_arm.items()}
        cap=region.split("_")[0]
        for a in ARMS:
            arm_stats[a]["max_redshift_mass_tv"] = [
                max(total_variation(d["arm"][a]["weighted_redshift_mass"][index],
                                    result["models"][cap][index][a]) for d in draws)
                for index in range(2)
            ]
        pair_stats = {}
        for a,b in PAIRS:
            pairs=zip(by_arm[a],by_arm[b],strict=True)
            vectors=[[x-y for x,y in zip(va,vb,strict=True)] for va,vb in pairs]
            columns=list(zip(*vectors,strict=True))
            pair=stats(columns)
            pair["component_means"] = {}
            for term in ("qso_only","lrg_only","interaction"):
                term_draws = [
                    [100*(x-y)/peak for x,y in zip(d["arm"][a][term],d["arm"][b][term],strict=True)]
                    for d in draws
                ]
                pair["component_means"][term] = [fmean(col) for col in zip(*term_draws,strict=True)]
            for i, expected in enumerate(pair["mean"]):
                assert abs(sum(v[i] for v in pair["component_means"].values())-expected) < 1e-10
            pair["variance_vs_unpaired"] = [
                variance(diff)/(variance(va)+variance(vb))
                for diff,va,vb in zip(columns,zip(*by_arm[a]),zip(*by_arm[b]),strict=True)
            ]
            pair_stats[a+"-minus-"+b]=pair
        records[region]={"k":k,"arms":arm_stats,"pairs":pair_stats}
    return {"model_total_variations":models,"regions":records}


if __name__=="__main__":
    source,destination=map(Path,sys.argv[1:])
    destination.write_text(json.dumps(reduce(json.loads(source.read_text())),indent=2,allow_nan=False)+"\n")
