"""
Tes khusus D* Lite (file baru, tidak mengubah tes template dosen).

Jalankan:  python -m pytest tests/test_dstar_lite.py -v
"""
import random
from pathlib import Path

import networkx as nx
import pytest

import algorithms  # noqa: F401  (memicu registrasi algoritma)
from algorithms.pathfinding.dstar_lite import DStarLite
from algorithms.registry import AlgorithmRegistry
from cases.scenario_loader import ScenarioLoader
from core.graph_model import SpatialGraphModel
from tests.test_scaffolding import SOTAScaffoldingAuditor

CASE_11 = Path(__file__).resolve().parent.parent / "cases" / "scenarios" / "case_11_korsleting_panel.yaml"

RUTE_AWAL = [300, 301, 302, 311, 202, 211, 107, 106, 102, 101, 900]
RUTE_AKHIR = [300, 301, 313, 314, 315, 316, 317, 214, 215, 216, 217, 105, 104, 900]


def _muat_case_11():
    loader = ScenarioLoader(CASE_11)
    return loader.build_graph_model(), loader.get_execution_plan()


def _event_data(event, plan):
    return {
        "edge": tuple(event["target_edge"]),
        "new_weight": event["new_weight"],
        "start": plan["start_node"],
        "goal": plan["goal_node"],
    }


def test_terdaftar_di_registry():
    assert "dstar_lite" in AlgorithmRegistry.available()
    assert AlgorithmRegistry.resolve("dstar") == "dstar_lite"
    # alias kategori milik Dijkstra tidak boleh bentrok
    assert AlgorithmRegistry.resolve("pathfinding") == "static_dijkstra"


def test_case_11_rute_awal():
    model, plan = _muat_case_11()
    solver = AlgorithmRegistry.create("dstar_lite", model)
    path, cost = solver.run(plan["start_node"], plan["goal_node"])
    assert path == RUTE_AWAL
    assert cost == 14


def test_case_11_rute_akhir_sama_dengan_dijkstra():
    model, plan = _muat_case_11()
    solver = AlgorithmRegistry.create("dstar_lite", model)
    solver.run(plan["start_node"], plan["goal_node"])
    path, cost = None, None
    for event in plan["events"]:
        path, cost = solver.handle_dynamic_event(_event_data(event, plan))
    assert path == RUTE_AKHIR
    assert cost == 15


def test_case_11_cocok_dijkstra_di_setiap_event():
    model_d, plan = _muat_case_11()
    model_s, _ = _muat_case_11()
    dijkstra = AlgorithmRegistry.create("static_dijkstra", model_d)
    dstar = AlgorithmRegistry.create("dstar_lite", model_s)
    assert dijkstra.run(plan["start_node"], plan["goal_node"]) == dstar.run(
        plan["start_node"], plan["goal_node"]
    )
    for event in plan["events"]:
        data = _event_data(event, plan)
        assert dijkstra.handle_dynamic_event(dict(data)) == dstar.handle_dynamic_event(dict(data))


def test_case_11_lolos_auditor_scaffolding():
    auditor = SOTAScaffoldingAuditor(DStarLite, str(CASE_11))
    assert auditor.run_full_diagnostic() is True


def test_log_tercatat_dan_sinkron():
    model, plan = _muat_case_11()
    solver = AlgorithmRegistry.create("dstar_lite", model)
    solver.run(plan["start_node"], plan["goal_node"])
    for event in plan["events"]:
        solver.handle_dynamic_event(_event_data(event, plan))
    assert solver.step_count > 0
    assert len(solver.delta_logs) == solver.step_count
    jenis = {log["event_type"] for log in solver.delta_logs}
    assert {"INITIALIZATION", "EXPAND_VERTEX", "UPDATE_WEIGHT_EVENT", "PATH_FOUND"} <= jenis


def _graf_acak(rng, jumlah_node):
    """Graf berarah acak yang dijamin ada jalur start->goal (rantai 0->1->...->n-1)."""
    model = SpatialGraphModel()
    for i in range(jumlah_node):
        model.add_spatial_node(node_id=i, label=f"N{i}", pos=[float(i), 0.0])
    sudah = set()
    for i in range(jumlah_node - 1):
        model.add_weighted_edge(u=i, v=i + 1, weight=float(rng.randint(1, 9)))
        sudah.add((i, i + 1))
    for _ in range(jumlah_node * 3):
        u, v = rng.sample(range(jumlah_node), 2)
        if (u, v) not in sudah:
            model.add_weighted_edge(u=u, v=v, weight=float(rng.randint(1, 9)))
            sudah.add((u, v))
    return model


@pytest.mark.parametrize("seed", range(40))
def test_acak_cocok_dengan_networkx(seed):
    """Bobot naik DAN turun secara acak: biaya D* Lite harus selalu sama dengan Dijkstra networkx."""
    rng = random.Random(seed)
    n = rng.randint(6, 25)
    model = _graf_acak(rng, n)
    solver = DStarLite(model)
    start, goal = 0, n - 1

    _, cost = solver.run(start, goal)
    assert cost == nx.dijkstra_path_length(model.nx_graph, start, goal, weight="weight")

    sisi = list(model.nx_graph.edges)
    for _ in range(25):
        u, v = rng.choice(sisi)
        bobot_baru = float(rng.choice([1, 2, 3, 5, 8, 20, 99]))
        path, cost = solver.handle_dynamic_event(
            {"edge": (u, v), "new_weight": bobot_baru, "start": start, "goal": goal}
        )
        harapan = nx.dijkstra_path_length(model.nx_graph, start, goal, weight="weight")
        assert cost == harapan
        total = sum(model.nx_graph[a][b]["weight"] for a, b in zip(path, path[1:]))
        assert total == harapan
        assert path[0] == start and path[-1] == goal
