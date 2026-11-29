from pathlib import Path
import pytest
from cases.scenario_loader import ScenarioLoader
from config.settings import DEFAULT_YAML_SCENARIO
from core.graph_model import SpatialGraphModel


def test_scenario_loader_file_not_found():
    """Memastikan loader melempar FileNotFoundError jika path YAML tidak valid."""
    with pytest.raises(FileNotFoundError):
        ScenarioLoader("invalid/path/non_existent.yaml")


def test_scenario_loader_structure():
    """Memastikan loader membaca metadata, topologi, dan execution_plan dengan benar."""
    loader = ScenarioLoader(DEFAULT_YAML_SCENARIO)

    metadata = loader.get_metadata()
    assert "case_id" in metadata
    assert "title" in metadata

    plan = loader.get_execution_plan()
    assert "start_node" in plan
    assert "goal_node" in plan
    assert "events" in plan
    assert isinstance(plan["events"], list)


def test_build_graph_model_integrity():
    """Memastikan loader berhasil mengonversi YAML menjadi objek SpatialGraphModel."""
    loader = ScenarioLoader(DEFAULT_YAML_SCENARIO)
    model = loader.build_graph_model()

    assert isinstance(model, SpatialGraphModel)
    
        # Audit Node & Edge Count Case 11 (Gedung H POLBAN)
    G = model.nx_graph
    assert len(G.nodes) == 48, f"Diharapkan 48 nodes, tetapi didapat {len(G.nodes)}"
    assert len(G.edges) == 53, f"Diharapkan 53 edges, tetapi didapat {len(G.edges)}"

    # Audit Atribut Spasial & Label Node
    assert G.nodes[300]["label"] == "L3 - Titik Awal (H-304)"
    assert "pos" in G.nodes[300]
    assert G[300][301]["weight"] == 1