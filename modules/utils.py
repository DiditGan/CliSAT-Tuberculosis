import networkx as nx
import matplotlib.pyplot as plt
import os

def save_to_dimacs(G, filename):
    """
    Mengubah Graf NetworkX ke format standar DIMACS (.clq).
    Format ini standar internasional untuk kompetisi Maximum Clique.
    
    Parameters:
    - G: NetworkX Graph
    - filename: Path output file (misal: 'data/03_dimacs/graph.clq')
    """
    # 1. Mapping node label (str) ke integer (1..N)
    nodes = list(G.nodes())
    node_map = {name: i+1 for i, name in enumerate(nodes)}
    
    # 2. Tulis File
    with open(filename, 'w') as f:
        # Header: p edge <Nodes> <Edges>
        f.write(f"p edge {G.number_of_nodes()} {G.number_of_edges()}\n")
        
        # Edges: e <src> <dst>
        for u, v in G.edges():
            f.write(f"e {node_map[u]} {node_map[v]}\n")
            
    print(f"[UTILS] File DIMACS tersimpan: {filename}")
    return node_map  # Kembalikan mapping biar bisa diterjemahkan balik nanti

def visualize_clique(G, clique_nodes, title="Maximum Clique Result"):
    """
    Visualisasi Graf dengan menonjolkan (highlight) node yang masuk Clique.
    """
    pos = nx.spring_layout(G, seed=42) # Posisi konsisten
    plt.figure(figsize=(10, 8))
    
    # 1. Gambar Node Biasa (Abu-abu)
    non_clique = [n for n in G.nodes() if n not in clique_nodes]
    nx.draw_networkx_nodes(G, pos, nodelist=non_clique, node_color='lightgray', node_size=300, alpha=0.6)
    
    # 2. Gambar Node Clique (Merah & Besar)
    nx.draw_networkx_nodes(G, pos, nodelist=clique_nodes, node_color='red', node_size=800, label='Target Protein')
    
    # 3. Gambar Edges
    # Edge biasa (tipis)
    nx.draw_networkx_edges(G, pos, alpha=0.2)
    # Edge dalam clique (tebal merah)
    clique_edges = [(u, v) for u in clique_nodes for v in clique_nodes if G.has_edge(u, v)]
    nx.draw_networkx_edges(G, pos, edgelist=clique_edges, width=2, edge_color='red')
    
    # 4. Label
    nx.draw_networkx_labels(G, pos, font_size=8)
    
    plt.title(title)
    plt.legend()
    plt.axis('off')
    plt.show()