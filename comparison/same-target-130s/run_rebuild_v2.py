"""v2 at a different target time: python run_rebuild_v2.py REPO OUT.json TARGET ROUTE METHOD..."""
import sys, json, time, copy
sys.path.insert(0, sys.argv[1])
from fiesta.config import load_config
from fiesta import compare as X
cfg = load_config(); cfg = copy.deepcopy(cfg); cfg["simulation"]["target_time_s"] = float(sys.argv[3])
exp = X.load_experiment(); route = sys.argv[4]
base = X.baseline(cfg, route); out = {"target_s": float(sys.argv[3]), "route": route, "baseline": base, "methods": {}}
for m in sys.argv[5:]:
    counts = exp["section_counts"] + (exp["extra_section_counts_inherit"] if exp["methods"][m]["start"] == "inherit" else [])
    t0 = time.time(); recs = X.run_ladder(cfg, exp, m, route, counts, "full", base["energy_J"])
    out["methods"][m] = {"records": recs, "wall_s": time.time() - t0}
    print(m, [(r.get("n"), r.get("saving_percent"), r.get("sims")) for r in recs], flush=True)
    json.dump(out, open(sys.argv[2], "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
