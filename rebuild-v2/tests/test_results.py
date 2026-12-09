"""Every reported result must meet the target and the throttle limits when
put back through the plain reference model. Skipped until run.py has run."""
import glob
import json
import os

import numpy as np
import pytest

from vehopt.model import simulate

RESULTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "results")
FILES = sorted(f for f in glob.glob(os.path.join(RESULTS, "*.json")) if not f.endswith("timing.json"))


@pytest.mark.skipif(not FILES, reason="no results yet: run `python run.py` first")
@pytest.mark.parametrize("path", FILES, ids=[os.path.basename(f) for f in FILES])
def test_reported_results_meet_target_and_limits(path):
    with open(path) as fh:
        d = json.load(fh)
    s = d["settings"]
    energies = []
    for row in d["results"]:
        u = np.array(row["throttles"])
        assert len(u) == row["N"]
        assert np.all((u > 0.1) & (u < 1.0))
        r = simulate(u, s["route_length_m"], s["course"])
        assert r.finished
        assert abs(r.time - s["target_s"]) <= 0.1
        assert r.min_position >= 0.0
        assert r.energy == pytest.approx(row["energy_J"], rel=1e-12, abs=0)
        assert row["verified"] and row["met_target"]
        energies.append(row["energy_J"])
    # each N in the chain 1, 2, 4, ... is never worse than the one before
    assert all(b <= a for a, b in zip(energies, energies[1:]))
    assert d["baseline"]["energy_J"] == energies[0]
