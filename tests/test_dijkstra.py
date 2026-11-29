import pytest
from algorithms.pathfinding.static_dijkstra import StaticDijkstra
from cases.scenario_loader import ScenarioLoader
from config.settings import DEFAULT_YAML_SCENARIO


@pytest.fixture
def loaded_scenario():
    """Fixture untuk menyiapkan model graf dan execution plan dari YAML."""
    loader = ScenarioLoader(DEFAULT_YAML_SCENARIO)
    model = loader.build_graph_model()
    plan = loader.get_execution_plan()
    return model, plan


def test_dijkstra_initial_run(loaded_scenario):
    """Memastikan Dijkstra menemukan rute awal case_11 (via Tangga Utama) dengan cost 14."""
    model, plan = loaded_scenario
    solver = StaticDijkstra(model)

    start = plan["start_node"]
    goal = plan["goal_node"]

    path, cost = solver.run(start, goal)

    # Ground Truth Case 11 Normal: H-304 (300) -> ... -> Tangga Utama (311) -> ... -> Titik Kumpul (900)
    assert path == [300, 301, 302, 311, 202, 211, 107, 106, 102, 101, 900], f"Rute awal salah: {path}"
    assert cost == 14, f"Cost awal salah: {cost}"


def test_dijkstra_dynamic_event_rerouting(loaded_scenario):
    """Memastikan Dijkstra mengalihkan rute ke Tangga Darurat 1 (cost 15) setelah seluruh event panel listrik."""
    model, plan = loaded_scenario
    solver = StaticDijkstra(model)

    start = plan["start_node"]
    goal = plan["goal_node"]

    # Run Phase 1
    solver.run(start, goal)

    # Run Phase 2: injeksi seluruh event ledakan panel listrik (4 edge menjadi bobot 99)
    new_path, new_cost = None, None
    for event in plan["events"]:
        event_data = {
            "edge": tuple(event["target_edge"]),
            "new_weight": event["new_weight"],
            "start": start,
            "goal": goal,
        }
        new_path, new_cost = solver.handle_dynamic_event(event_data)

    # Ground Truth Pasca Event: akses Tangga Utama (302 -> 311) tertutup,
    # rute dialihkan via Tangga Darurat 1 (314-317) dengan total cost 15.
    assert new_path == [300, 301, 313, 314, 315, 316, 317, 214, 215, 216, 217, 105, 104, 900], f"Rute baru pasca-event salah: {new_path}"
    assert new_cost == 15, f"Cost baru pasca-event salah: {new_cost}"
    assert 311 not in new_path, "Rute baru masih melewati Tangga Utama yang tertutup"

def test_dijkstra_tracing_logs(loaded_scenario):
    """Memastikan logging kuantitatif (step count & delta logs) terekam secara otomatis."""
    model, plan = loaded_scenario
    solver = StaticDijkstra(model)

    solver.run(plan["start_node"], plan["goal_node"])

    assert solver.step_count > 0, "Step count tidak bertambah"
    assert len(solver.delta_logs) > 0, "Delta logs kosong"
    
    # Audit struktur log pertama
    first_log = solver.delta_logs[0]
    assert "step" in first_log
    assert "event_type" in first_log
    assert "mutations" in first_log
    assert first_log["event_type"] == "INITIALIZATION"