"""v1 at a different target time: python run_rebuild_v1.py V1_DIR OUT.json TARGET ROUTE"""
import sys, json, time, copy
sys.path.insert(0, sys.argv[1])
from fiesta.config import load_config, Case
from fiesta.optimise import constant_baseline, optimise_profile
cfg = copy.deepcopy(load_config()); cfg["simulation"]["target_time_s"] = float(sys.argv[3])
opt = cfg["optimiser"]; case = Case(cfg, sys.argv[4])
b = constant_baseline(case, opt); E0 = b["result"].energy_J
out = {"target_s": float(sys.argv[3]), "route": sys.argv[4], "baseline": {"energy_J": E0, "throttle": b["throttle"], "time_s": b["result"].time_s, "sims": b["sim_calls"]}, "runs": []}
for n in opt["section_counts"]:
    p = optimise_profile(case, n, opt, int(opt["budgets"]["full"][str(n)])); r = p["result"]
    if r is None:
        row = {"n": n, "energy_J": None, "time_s": None, "saving_percent": None, "sims": p["sim_calls"], "runtime_s": p["runtime_s"], "throttle": None, "message": "no run inside the time window: " + p["outer_message"]}
        out["runs"].append(row); print(json.dumps(row), flush=True); json.dump(out, open(sys.argv[2], "w"), indent=1); continue
    row = {"n": n, "energy_J": r.energy_J, "time_s": r.time_s, "saving_percent": 100 * (1 - r.energy_J / E0),
           "sims": p["sim_calls"], "runtime_s": p["runtime_s"], "throttle": [float(x) for x in r.throttle], "message": p["outer_message"]}
    out["runs"].append(row); print(json.dumps({k: row[k] for k in ("n", "saving_percent", "sims", "runtime_s")}), flush=True)
    json.dump(out, open(sys.argv[2], "w"), indent=1)
