import heapq

from algorithms.pathfinding.static_dijkstra import StaticDijkstra
from algorithms.registry import AlgorithmRegistry

INF = float("inf")


class DStarLite(StaticDijkstra):
    """
    D* Lite (Koenig & Likhachev, 2002) untuk rute evakuasi dinamis.

    Ide utamanya:
    - Pencarian dilakukan MUNDUR, dari goal ke start. Jadi nilai g(s) = jarak s ke goal.
    - Tiap node punya dua angka: g (nilai yang sudah "diakui") dan
      rhs (nilai "satu langkah ke depan" yang dihitung dari tetangganya).
    - Node yang g-nya beda dengan rhs-nya disebut tidak konsisten, dan disimpan di antrean U.
      Hanya node tidak konsisten yang dikerjakan ulang. Inilah yang membuat D* Lite lebih
      hemat daripada Dijkstra yang menghitung ulang dari nol saat ada event.
    - Waktu bobot sebuah edge berubah, cukup perbarui rhs node di pangkal edge itu,
      lalu jalankan compute_shortest_path() lagi.
    """

    SUPPORTED_EVENT_TYPES = frozenset({"DYNAMIC_EDGE_WEIGHT"})

    def __init__(self, graph_model):
        super().__init__(graph_model)
        self.g = {}            # g[s]   : jarak s ke goal yang sudah diakui
        self.rhs = {}          # rhs[s] : jarak s ke goal hasil lihat tetangga
        self.km = 0.0          # penambah key bila start berpindah (0 jika start tetap)
        self.start = None
        self.goal = None
        self._heap = []        # heap berisi (key1, key2, nomor_urut, node)
        self._active = {}      # node -> nomor_urut entri heap yang masih berlaku
        self._counter = 0      # penomoran entri heap supaya entri lama bisa diabaikan
        self.expansions = 0    # berapa kali node di-expand (untuk laporan)

    # ------------------------------------------------------------------
    # Bagian kecil yang dipakai berulang
    # ------------------------------------------------------------------
    def heuristic(self, a: int, b: int) -> float:
        """
        Tebakan jarak dari node a ke node b. Sementara nol (sah menurut makalah:
        tidak negatif dan konsisten). Kalau dosen mewajibkan heuristik dari 'pos',
        cukup ganti isi fungsi ini, bagian lain tidak perlu diubah.
        """
        return 0.0

    def cost(self, u: int, v: int) -> float:
        """Bobot edge u -> v yang berlaku saat ini."""
        return self.graph[u][v].get("weight", 1)

    def calculate_key(self, s: int):
        """Prioritas node s: (min(g, rhs) + h(start, s) + km, min(g, rhs))."""
        m = min(self.g[s], self.rhs[s])
        return (m + self.heuristic(self.start, s) + self.km, m)

    # ------------------------------------------------------------------
    # Antrean prioritas U (heap + penghapusan "malas")
    # ------------------------------------------------------------------
    def _queue_insert(self, s: int, key) -> None:
        self._counter += 1
        self._active[s] = self._counter
        heapq.heappush(self._heap, (key[0], key[1], self._counter, s))

    def _queue_remove(self, s: int) -> None:
        # Entri di heap tidak dibuang sekarang, cukup ditandai tidak berlaku lagi.
        self._active.pop(s, None)

    def _clean_top(self) -> None:
        while self._heap and self._active.get(self._heap[0][3]) != self._heap[0][2]:
            heapq.heappop(self._heap)

    def top_key(self):
        self._clean_top()
        if not self._heap:
            return (INF, INF)
        return (self._heap[0][0], self._heap[0][1])

    def queue_size(self) -> int:
        return len(self._active)

    # ------------------------------------------------------------------
    # Inti algoritma
    # ------------------------------------------------------------------
    def update_vertex(self, u: int) -> None:
        """Hitung ulang rhs[u], lalu masukkan/keluarkan u dari antrean sesuai konsistensinya."""
        if u != self.goal:
            best = INF
            for v in self.graph.successors(u):
                candidate = self.cost(u, v) + self.g[v]
                if candidate < best:
                    best = candidate
            self.rhs[u] = best
        self._queue_remove(u)
        if self.g[u] != self.rhs[u]:
            self._queue_insert(u, self.calculate_key(u))

    def compute_shortest_path(self) -> None:
        """Kerjakan node tidak konsisten sampai start konsisten dan tidak ada node yang lebih penting."""
        while True:
            top = self.top_key()
            start_key = self.calculate_key(self.start)
            if not (top < start_key or self.rhs[self.start] != self.g[self.start]):
                break
            if not self._heap:
                break

            k1, k2, _, u = heapq.heappop(self._heap)
            self._active.pop(u, None)
            k_old = (k1, k2)
            k_new = self.calculate_key(u)

            if k_old < k_new:
                # Prioritasnya sudah usang (terjadi bila start berpindah): masukkan lagi.
                self._queue_insert(u, k_new)
                continue

            self.expansions += 1
            g_before = self.g[u]

            if self.g[u] > self.rhs[u]:
                # Overconsistent: ketemu jalan yang lebih pendek, akui nilai barunya.
                self.g[u] = self.rhs[u]
                kind = "OVERCONSISTENT"
                for p in self.graph.predecessors(u):
                    self.update_vertex(p)
            else:
                # Underconsistent: nilai lama terlalu optimis, buang lalu hitung ulang.
                self.g[u] = INF
                kind = "UNDERCONSISTENT"
                for p in self.graph.predecessors(u):
                    self.update_vertex(p)
                self.update_vertex(u)

            self.log_step(
                event_type="EXPAND_VERTEX",
                state_mutations={
                    "current_node": u,
                    "kind": kind,
                    "key": list(k_old),
                    "g_before": g_before,
                    "g_after": self.g[u],
                    "rhs": self.rhs[u],
                    "queue_size": self.queue_size(),
                },
            )

    def extract_path(self):
        """Dari start, ikuti tetangga yang membuat cost(s, v) + g[v] paling kecil sampai goal."""
        if self.g[self.start] == INF:
            return []
        path = [self.start]
        current = self.start
        visited = {self.start}
        while current != self.goal:
            best_node = None
            best_value = INF
            for v in self.graph.successors(current):
                value = self.cost(current, v) + self.g[v]
                if value < best_value:
                    best_value = value
                    best_node = v
            if best_node is None or best_node in visited:
                return []
            path.append(best_node)
            visited.add(best_node)
            current = best_node
        return path

    # ------------------------------------------------------------------
    # Kontrak dengan simulation_runner
    # ------------------------------------------------------------------
    def run(self, start_node: int, goal_node: int):
        self.start = start_node
        self.goal = goal_node
        self.km = 0.0
        self.expansions = 0
        self._heap = []
        self._active = {}
        self._counter = 0
        self.g = {node: INF for node in self.graph.nodes}
        self.rhs = {node: INF for node in self.graph.nodes}

        self.rhs[goal_node] = 0
        self._queue_insert(goal_node, self.calculate_key(goal_node))

        self.log_step(
            event_type="INITIALIZATION",
            state_mutations={
                "start_node": start_node,
                "goal_node": goal_node,
                "km": self.km,
                "queue_size": self.queue_size(),
            },
        )

        self.compute_shortest_path()
        return self._report_path()

    def handle_dynamic_event(self, event_data: dict):
        edge = event_data["edge"]
        new_weight = event_data["new_weight"]
        u, v = edge[0], edge[1]

        new_start = event_data.get("start", self.start)
        new_goal = event_data.get("goal", self.goal)
        old_weight = self.cost(u, v)

        # Ubah bobot di graf
        self.graph[u][v]["weight"] = new_weight
        self.log_step(
            event_type="UPDATE_WEIGHT_EVENT",
            state_mutations={
                "target_edge": [u, v],
                "old_weight": old_weight,
                "new_weight": new_weight,
            },
        )

        # Kalau goal berganti, rencana lama tidak berlaku lagi: mulai dari awal.
        if new_goal != self.goal:
            return self.run(new_start, new_goal)

        # Kalau start berpindah, key lama jadi usang: tambahkan jarak perpindahan ke km.
        if new_start != self.start:
            self.km += self.heuristic(self.start, new_start)
            self.start = new_start

        # Hanya node di pangkal edge yang rhs-nya terpengaruh.
        self.update_vertex(u)
        self.compute_shortest_path()
        return self._report_path()

    def _report_path(self):
        path = self.extract_path()
        cost = self.g[self.start] if path else INF
        self.log_step(
            event_type="PATH_FOUND",
            state_mutations={
                "active_path": path,
                "total_cost": cost,
                "expansions_total": self.expansions,
            },
        )
        return path, cost


# Registrasi algoritma ke sistem template
AlgorithmRegistry.register("dstar_lite", DStarLite)
AlgorithmRegistry.register_alias("dstar", "dstar_lite")
