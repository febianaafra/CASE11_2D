from algorithms.registry import AlgorithmRegistry
from core.base_algorithm import BaseGraphAlgorithm


class DStarLite(BaseGraphAlgorithm):
    """
    Kerangka dasar Algoritma D* Lite (Zi-04).
    """

    SUPPORTED_EVENT_TYPES = frozenset({"DYNAMIC_EDGE_WEIGHT"})

    def __init__(self, graph_model):
        super().__init__(graph_model)
        # TODO: Inisialisasi struktur data g, rhs, k_m, dan Priority Queue U

    def compute_shortest_path(self):
        """Menghitung/merevisi rute secara bertahap."""
        pass

    def find_path(self):
        """Menghasilkan rute terpendek."""
        pass

    def run(self, start_node: int, goal_node: int):
        """Pencarian awal. Harus mengembalikan (path, cost) dan memanggil self.log_step(...)."""
        raise NotImplementedError("DStarLite.run belum diisi")

    def handle_dynamic_event(self, event_data: dict):
        """
        Merespons perubahan bobot edge dari event dinamis.
        event_data berisi: edge (tuple u, v), new_weight, start, goal.
        Harus mengembalikan (path, cost) dan memanggil self.log_step(...).
        """
        raise NotImplementedError("DStarLite.handle_dynamic_event belum diisi")


# Registrasi algoritma ke sistem template
AlgorithmRegistry.register("dstar_lite", DStarLite)
AlgorithmRegistry.register_alias("dstar", "dstar_lite")
