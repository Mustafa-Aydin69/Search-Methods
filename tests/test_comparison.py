from algorithms.registry import create_algorithms
from core.comparison import run_comparison


def test_runs_five_algorithms_without_bds(romania, sld):
    results = run_comparison(create_algorithms(sld), romania)
    assert [r.algorithm for r in results] == ["UCS", "IDS", "A*", "SMA*", "RBFS"]


def test_expected_costs(romania, sld):
    costs = {r.algorithm: r.cost for r in run_comparison(create_algorithms(sld), romania)}
    assert costs == {"UCS": 418, "IDS": 450, "A*": 418, "SMA*": 418, "RBFS": 418}
