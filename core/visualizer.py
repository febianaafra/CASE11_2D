import matplotlib.pyplot as plt
import networkx as nx

NODE_SIZE = 600


class SimpleGraphVisualizer:

    def __init__(self, graph: nx.DiGraph):
        self.graph = graph
        # Ambil posisi node dari attribute 'pos' di YAML
        self.pos = nx.get_node_attributes(graph, "pos")
        # Jika pos tidak didefinisikan, gunakan spring layout otomatis
        if not self.pos:
            self.pos = nx.spring_layout(graph)

    def draw_snapshot(
        self, title: str, active_path=None, highlighted_edge=None
    ):
        """Menggambar snapshot kondisi graf saat ini."""
        plt.figure(figsize=(16, 9))
        plt.title(title, fontsize=12, fontweight="bold")

        # 1. Gambar Semua Node
        nx.draw_networkx_nodes(
            self.graph,
            self.pos,
            node_size=NODE_SIZE,
            node_color="lightblue",
            edgecolors="black",
        )

        # Label node: cukup nomor supaya tidak bertumpuk
        # (nama tempat lengkap ada di 'label' pada file YAML)
        node_labels = {node: str(node) for node in self.graph.nodes}
        nx.draw_networkx_labels(
            self.graph, self.pos, labels=node_labels, font_size=8
        )

        # 2. Gambar Semua Edge (Default: Hitam/Abu-abu)
        nx.draw_networkx_edges(
            self.graph,
            self.pos,
            edgelist=self.graph.edges(),
            edge_color="gray",
            arrows=True,
            arrowsize=12,
            node_size=NODE_SIZE,
        )

        # 3. Highlight Edge Khusus (Misal: Edge yang tersumbat -> Merah Tebal)
        if highlighted_edge:
            nx.draw_networkx_edges(
                self.graph,
                self.pos,
                edgelist=[highlighted_edge],
                edge_color="red",
                width=3,
                arrows=True,
                arrowsize=16,
                node_size=NODE_SIZE,
            )

        # 4. Highlight Rute Hasil Algoritma (Warna Hijau Tebal)
        if active_path and len(active_path) > 1:
            path_edges = list(zip(active_path[:-1], active_path[1:]))
            nx.draw_networkx_edges(
                self.graph,
                self.pos,
                edgelist=path_edges,
                edge_color="green",
                width=3,
                arrows=True,
                arrowsize=16,
                node_size=NODE_SIZE,
            )

        # 5. Label Bobot Edge (Jarak/Waktu): digambar paling akhir supaya
        #    tidak tertutup garis, tulisan lurus, dengan latar putih tipis
        edge_labels = nx.get_edge_attributes(self.graph, "weight")
        nx.draw_networkx_edge_labels(
            self.graph,
            self.pos,
            edge_labels=edge_labels,
            font_size=8,
            rotate=False,
            bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.9),
        )

        plt.axis("off")
        plt.tight_layout()
        plt.show()