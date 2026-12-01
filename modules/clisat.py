import networkx as nx
import time

class CliSATSolver:
    def __init__(self, graph):
        self.G = graph
        self.max_clique = []
        self.lb = 0

    def _get_neighbors(self, node):
        return set(self.G.neighbors(node))

    def _greedy_heuristic(self, candidates):
        """Line 2: Heuristik awal (Greedy) untuk mendapatkan Lower Bound (lb)"""
        clique = []
        cands = set(candidates)
        while cands:
            # Pilih node dengan derajat tertinggi di subgraph kandidat
            v = max(cands, key=lambda x: len(self._get_neighbors(x).intersection(cands)))
            clique.append(v)
            cands = cands.intersection(self._get_neighbors(v))
        return clique

    def _greedy_coloring(self, nodes):
        """Line 24 & 27: Menghitung Upper Bound menggunakan Pewarnaan Graf"""
        colors = {}
        for node in nodes:
            neighbor_colors = {colors.get(neigh) for neigh in self._get_neighbors(node) if neigh in colors}
            color = 0
            while color in neighbor_colors:
                color += 1
            colors[node] = color
        return len(set(colors.values())), colors

    def _find_max_clique_recursive(self, candidates, current_clique):
        """Line 7 & 9: Fungsi Rekursif Utama (Branch and Bound)"""
        # Pruning 1: Ukuran dasar
        if len(current_clique) + len(candidates) <= self.lb:
            return

        # Pruning 2: Coloring Bound (Lebih ketat)
        ub_color, color_map = self._greedy_coloring(candidates)
        if len(current_clique) + ub_color <= self.lb:
            return

        # Sorting: Proses node dengan warna terbesar lebih dulu (Color Order)
        sorted_candidates = sorted(candidates, key=lambda x: color_map[x], reverse=True)

        while sorted_candidates:
            v = sorted_candidates.pop(0)

            # Pruning 3: Look-ahead check
            # Ditambah + 1 karena color_map bersifat 0-based index
            if len(current_clique) + color_map[v] + 1 <= self.lb:
                break

            new_clique = current_clique + [v]
            new_candidates = [u for u in sorted_candidates if u in self._get_neighbors(v)]

            if not new_candidates:
                if len(new_clique) > self.lb:
                    self.lb = len(new_clique)
                    self.max_clique = new_clique
            else:
                self._find_max_clique_recursive(new_candidates, new_clique)

    def solve(self):
        """Fungsi Utama (Main Loop)"""
        start_time = time.time()
        
        # Sort node berdasarkan derajat (kecil ke besar) untuk inisialisasi
        nodes_sorted = sorted(self.G.nodes(), key=lambda n: self.G.degree(n))

        # Heuristik Awal
        initial_clique = self._greedy_heuristic(nodes_sorted)
        self.max_clique = initial_clique
        self.lb = len(initial_clique)
        
        # Iterasi Mundur (Degeneracy Ordering Logic)
        nodes_to_process = list(reversed(nodes_sorted))
        
        for i, v in enumerate(nodes_to_process):
            if len(self.max_clique) >= (len(nodes_to_process) - i):
                break

            candidates = [u for u in nodes_to_process[i+1:] if u in self._get_neighbors(v)]
            self._find_max_clique_recursive(candidates, [v])

        return {
            "max_clique": self.max_clique,
            "size": self.lb,
            "time": time.time() - start_time
        }