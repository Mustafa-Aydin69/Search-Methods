"""Smoke tests for the real screens, rendered offscreen."""

import pytest

from algorithms.astar import AStarSearch
from algorithms.registry import create_algorithms
from core.map_loader import load_map
from tests.conftest import ROMANIA

EXPECTED_COST = {"UCS": "418", "IDS": "450", "BDS": "418", "A*": "418", "SMA*": "418", "RBFS": "418"}


@pytest.fixture
def map_data():
    return load_map(ROMANIA)


@pytest.fixture
def simulator(qt_app, map_data, sld):
    from ui.simulator_window import SimulatorWindow
    return SimulatorWindow(map_data, create_algorithms(sld))


@pytest.mark.parametrize("index,name", list(enumerate(EXPECTED_COST)))
def test_each_algorithm_shows_expected_cost_on_last_step(simulator, index, name):
    simulator.algorithm_combo.setCurrentIndex(index)
    assert "Arama bitince" in simulator.result_panel.cost.text()  # hidden while replaying
    simulator.player.last()
    assert simulator.result_panel.cost.text() == EXPECTED_COST[name]
    assert simulator.result_panel.time.text().endswith("çalıştırmaya göre)")


def test_comparison_lists_five_algorithms_in_order(simulator):
    simulator.run_all()
    table = simulator.comparison_table
    names = [table.item(r, 0).text() for r in range(table.rowCount())]
    assert names == ["UCS", "IDS", "A*", "SMA*", "RBFS"]
    simulator.comparison_dialog.close()


def test_welcome_buttons_emit_signals(qt_app, map_data, sld):
    from ui.welcome_window import WelcomeWindow
    window = WelcomeWindow(map_data, AStarSearch(sld))
    fired = []
    window.open_simulator.connect(lambda: fired.append("open"))
    window.show_how_it_works.connect(lambda: fired.append("how"))
    window.open_button.click()
    window.how_button.click()
    assert fired == ["open", "how"]
    window.close()


def test_how_it_works_mentions_every_algorithm(qt_app, sld):
    from ui.how_it_works_dialog import HowItWorksDialog
    dialog = HowItWorksDialog(create_algorithms(sld), "Arad", "Bucharest")  # keep a reference: Qt owns the C++ side
    text = dialog.browser.toPlainText()
    for name in EXPECTED_COST:
        assert name in text
    assert "Çözüm yok" in text
