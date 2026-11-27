from algorithms.registry import create_algorithms


def test_six_algorithms_in_menu_order(sld):
    names = [a.name for a in create_algorithms(sld)]
    assert names == ["UCS", "IDS", "BDS", "A*", "SMA*", "RBFS"]


def test_informed_algorithms_share_one_heuristic(sld):
    informed = [a for a in create_algorithms(sld) if hasattr(a, "heuristic")]
    assert [a.name for a in informed] == ["A*", "SMA*", "RBFS"]
    assert all(a.heuristic is sld for a in informed)


def test_every_algorithm_has_a_description(sld):
    assert all(a.description for a in create_algorithms(sld))
