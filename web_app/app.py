import os
import sys
import pandas as pd
import networkx as nx
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import requests
import io
from flask import Flask, render_template, request, redirect, url_for
from pyvis.network import Network  # <-- Library Visualisasi Interaktif
import plotly.graph_objects as go

# Setup Path (Sudah sangat aman dari ModuleNotFoundError)
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from modules.clisat import CliSATSolver
from modules.api_string import fetch_from_string_db
# get_functional_enrichment telah dihapus sesuai Revisi 1
from modules.utils import save_to_dimacs

# Config Flask
TEMPLATE_DIR = os.path.join(current_dir, 'templates')
STATIC_DIR = os.path.join(current_dir, 'static')
UPLOAD_FOLDER = os.path.join(current_dir, 'uploads')
DIMACS_DIR = os.path.join(STATIC_DIR, 'dimacs')  # Agar mudah diunduh (Revisi 4)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(DIMACS_DIR, exist_ok=True)

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ==========================================
# --- HELPER VISUALISASI ---
# ==========================================

def plot_score_distribution(df, output_filename='dist_plot.png'):
    plt.figure(figsize=(8, 5))
    sns.histplot(df['combined_score'], bins=20, kde=True, color='#1e3c72') # Warna 30% Sekunder
    plt.axvline(0.4, color='orange', linestyle='--', label='Medium (0.4)')
    plt.axvline(0.7, color='green', linestyle='--', label='High (0.7)')
    plt.axvline(0.9, color='#e63946', linestyle='--', label='Highest (0.9)') # Warna 10% Aksen
    plt.title("Distribusi Confidence Score Interaksi Protein")
    plt.xlabel("Score (0.0 - 1.0)")
    plt.ylabel("Frekuensi")
    plt.legend()
    plt.savefig(os.path.join(STATIC_DIR, output_filename), bbox_inches='tight')
    plt.close()
    return output_filename

def plot_execution_time(comparison_stats, output_filename='time_plot.png'):
    plt.figure(figsize=(8, 5))
    thresholds = [r['thresh'] for r in comparison_stats]
    times = [r['time'] for r in comparison_stats]
    plt.plot(thresholds, times, marker='o', linestyle='-', color='#e63946', linewidth=2.5, markersize=8)
    plt.title("Perbandingan Waktu Eksekusi (CliSAT)")
    plt.xlabel("Threshold")
    plt.ylabel("Waktu (detik)")
    plt.grid(True, linestyle='--', alpha=0.5)
    plt.savefig(os.path.join(STATIC_DIR, output_filename), bbox_inches='tight')
    plt.close()
    return output_filename

# Plot graph statis diganti menjadi PyVis Interaktif (Revisi 3)
def generate_interactive_clisat(G, max_clique, output_filename='clisat_interactive.html'):
    # 1. Kunci posisi (Layout) graf agar statis dan rapi menggunakan NetworkX
    pos = nx.spring_layout(G, seed=42) # Seed 42 memastikan posisinya tidak berubah-ubah

    # 2. Siapkan wadah untuk koordinat Garis (Edge)
    edge_x = []
    edge_y = []
    clique_edge_x = []
    clique_edge_y = []

    for u, v in G.edges():
        x0, y0 = pos[u]
        x1, y1 = pos[v]
        if u in max_clique and v in max_clique:
            # Garis tebal untuk target clique
            clique_edge_x.extend([x0, x1, None])
            clique_edge_y.extend([y0, y1, None])
        else:
            # Garis tipis untuk interaksi biasa
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

    # 3. Buat objek visual Garis
    edge_trace = go.Scatter(
        x=edge_x, y=edge_y,
        line=dict(width=1, color='#e0e0e0'),
        hoverinfo='none',
        mode='lines')

    clique_edge_trace = go.Scatter(
        x=clique_edge_x, y=clique_edge_y,
        line=dict(width=4, color='#e63946'),
        hoverinfo='none',
        mode='lines')

    # 4. Siapkan koordinat dan warna untuk Titik Protein (Node)
    node_x = []
    node_y = []
    node_hover_text = []
    node_text_label = []
    node_color = []
    node_size = []

    for node in G.nodes():
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        
        if node in max_clique:
            node_color.append('#e63946') # Merah Aksen 10%
            node_size.append(40)         # Ukuran Besar
            node_hover_text.append(f'<b>Target Terapi (Clique): {node}</b>')
            node_text_label.append(f'<b>{node}</b>') # Tampilkan teks permanen
        else:
            node_color.append('#b3c6e6') # Biru Pudar Sekunder
            node_size.append(15)         # Ukuran Kecil
            node_hover_text.append(f'Protein: {node}')
            node_text_label.append('')   # Sembunyikan teks agar tidak berantakan

    # 5. Buat objek visual Titik Protein
    node_trace = go.Scatter(
        x=node_x, y=node_y,
        mode='markers+text',
        text=node_text_label,
        textposition="top center",
        hoverinfo='text',
        hovertext=node_hover_text,
        textfont=dict(color='#e63946', size=14),
        marker=dict(
            showscale=False,
            color=node_color,
            size=node_size,
            line_width=2,
            line_color='white'))

    # 6. Rakit semua bagian menjadi satu figur kanvas interaktif
    fig = go.Figure(data=[edge_trace, clique_edge_trace, node_trace],
                 layout=go.Layout(
                    showlegend=False,
                    hovermode='closest',
                    margin=dict(b=0, l=0, r=0, t=0), # Hilangkan margin agar memenuhi kotak
                    xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                    yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                    plot_bgcolor='white' # Background putih bersih (Sesuai tema 60-30-10)
                 ))

    # 7. Simpan sebagai file HTML tanpa embel-embel library utuh agar ringan
    filepath = os.path.join(STATIC_DIR, output_filename)
    fig.write_html(filepath, full_html=False, include_plotlyjs='cdn')
    
    return output_filename

# ==========================================
# --- ROUTES / LOGIKA SISTEM ---
# ==========================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/process_input', methods=['POST'])
def process_input():
    raw_proteins = []
    raw_table_headers = []
    raw_table_rows = []
    
    # 1. Deteksi Mode Upload Excel
    file = request.files.get('file')
    if file and file.filename != '':
        try:
            df_input = pd.read_excel(file)
            raw_proteins = df_input.iloc[:, 0].dropna().astype(str).tolist()
            raw_table_headers = df_input.columns.tolist()
            raw_table_rows = df_input.fillna('-').values.tolist()
        except Exception as e:
            return f"Gagal membaca Excel: {e}", 400

    # 2. Deteksi Mode Input Manual (Text)
    elif request.form.get('protein_text', '').strip() != '':
        text_data = request.form.get('protein_text', '')
        raw_proteins = [p.strip() for p in text_data.replace(',', ' ').split() if p.strip()]
        raw_table_headers = ["Protein (Input Manual)"]
        raw_table_rows = [[p] for p in raw_proteins]

    # 3. Deteksi Mode Cari via UniProt API (Filter Homo Sapiens 9606)
    elif request.form.get('uniprot_query', '').strip() != '':
        query = request.form.get('uniprot_query', '')
        uniprot_url = f"https://rest.uniprot.org/uniprotkb/search?query=({query})+AND+(taxonomy_id:9606)&format=json&size=200"
        
        try:
            response = requests.get(uniprot_url)
            raw_table_headers = ["Entry (ID)", "Entry Name", "Gene Names", "Protein Name", "Length"]
            
            if response.status_code == 200:
                results = response.json().get('results', [])
                for res in results:
                    entry = res.get('primaryAccession', '-')
                    entry_name = res.get('uniProtkbId', '-')
                    
                    genes = res.get('genes', [])
                    gene_names = [g.get('geneName', {}).get('value', '') for g in genes if 'geneName' in g]
                    gene_str = ', '.join(gene_names) if gene_names else '-'
                    
                    prot_desc = res.get('proteinDescription', {}).get('recommendedName', {}).get('fullName', {}).get('value', '-')
                    length = res.get('sequence', {}).get('length', '-')
                    
                    raw_table_rows.append([entry, entry_name, gene_str, prot_desc, length])
                    
                    if genes and genes[0].get('geneName', {}).get('value', ''):
                        raw_proteins.append(genes[0].get('geneName', {}).get('value', ''))
                    else:
                        raw_proteins.append(entry) 
        except Exception as e:
            return f"Error UniProt API: {e}", 500

    # =========================================================
    # PREPROCESSING: Pembersihan Ekstra & Deduplication
    # =========================================================
    
    raw_proteins = [str(p).strip().upper() for p in raw_proteins]
    raw_proteins = [p for p in raw_proteins if p != '' and p != 'NAN' and p != 'NAT']
    clean_proteins = list(dict.fromkeys(raw_proteins))

    overview_data = {
        'total_raw': len(raw_proteins),
        'total_clean': len(clean_proteins),
        'duplicates_removed': len(raw_proteins) - len(clean_proteins),
        'clean_proteins_list': clean_proteins,
        'raw_headers': raw_table_headers,
        'raw_rows': raw_table_rows
    }

    return render_template('overview_data.html', data=overview_data)

@app.route('/build_network', methods=['POST'])
def build_network():
    clean_proteins_str = request.form.get('clean_proteins', '')
    protein_list = [p.strip() for p in clean_proteins_str.split(',') if p.strip()]

    if not protein_list: return "Daftar protein tidak valid", 400

    df_network = fetch_from_string_db(protein_list, species=9606, threshold=400)
    if df_network is None or df_network.empty: return "Interaksi tidak ditemukan.", 404

    col_map = {'preferredName_A': '#node1', 'preferredName_B': 'node2', 'score': 'combined_score'}
    df_network = df_network.rename(columns=col_map)
    if 'node1' in df_network.columns: df_network = df_network.rename(columns={'node1': '#node1'})

    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_network.csv')
    df_network.to_csv(temp_path, index=False)

    string_identifiers = "%0d".join(protein_list)
    stats_network = []
    
    for th, score_int in [(0.4, 400), (0.7, 700), (0.9, 900)]:
        df_th = df_network[df_network['combined_score'] >= th]
        label = 'Medium' if th==0.4 else ('High' if th==0.7 else 'Highest')
        img_url = f"https://string-db.org/api/image/network?identifiers={string_identifiers}&species=9606&required_score={score_int}&network_flavor=evidence"

        if not df_th.empty:
            G_th = nx.from_pandas_edgelist(df_th, '#node1', 'node2')
            stats_network.append({'score': th, 'label': label, 'nodes': G_th.number_of_nodes(), 'edges': G_th.number_of_edges(), 'string_image': img_url})
        else:
            stats_network.append({'score': th, 'label': label, 'nodes': 0, 'edges': 0, 'string_image': img_url})

    return render_template('overview_network.html', stats=stats_network, temp_file='temp_network.csv')


@app.route('/run_clisat', methods=['POST'])
def run_clisat():
    temp_file = request.form.get('temp_file', 'temp_network.csv')
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], temp_file)
    if not os.path.exists(temp_path): return "File jaringan sementara tidak ditemukan.", 404
        
    df_network = pd.read_csv(temp_path)
    
    # Ambil data untuk Preview di Dasbor (Revisi 4)
    preview_data = df_network.head(100).to_dict('records')
    
    dist_plot = plot_score_distribution(df_network, 'dist_plot.png')
    
    unique_nodes = pd.concat([df_network['#node1'], df_network['node2']]).unique()
    string_identifiers = "%0d".join(unique_nodes)
    
    results = {}
    comparison_stats = []
    
    for th, score_int in [(0.4, 400), (0.7, 700), (0.9, 900)]:
        df_th = df_network[df_network['combined_score'] >= th]
        label = 'Medium' if th==0.4 else ('High' if th==0.7 else 'Highest')
        
        if df_th.empty:
            comparison_stats.append({'thresh': th, 'label': label, 'time': 0, 'size': 0, 'nodes': 0, 'edges': 0})
            continue
            
        G_th = nx.from_pandas_edgelist(df_th, '#node1', 'node2')
        
        dimacs_file = os.path.join(DIMACS_DIR, f'graph_{label}.clq')
        save_to_dimacs(G_th, dimacs_file)
        
        solver = CliSATSolver(G_th)
        res = solver.solve()
        
        # Buat File HTML PyVis Interaktif (Revisi 3)
        interactive_filename = f'clisat_interactive_{label}.html'
        generate_interactive_clisat(G_th, res['max_clique'], interactive_filename)
            
        img_url = f"https://string-db.org/api/image/network?identifiers={string_identifiers}&species=9606&required_score={score_int}&network_flavor=evidence"
            
        results[label] = {
            'threshold': th, 'nodes': G_th.number_of_nodes(), 'edges': G_th.number_of_edges(),
            'clique_size': res['size'], 'clique_members': res['max_clique'], 'time': round(res['time'], 5),
            'interactive_graph': interactive_filename,
            'string_image': img_url 
        }
        
        comparison_stats.append({'thresh': th, 'label': label, 'time': round(res['time'], 5), 'size': res['size'], 'nodes': G_th.number_of_nodes(), 'edges': G_th.number_of_edges()})
        
    time_plot = plot_execution_time(comparison_stats, 'time_plot.png')
    
    # preview_data dioper ke HTML untuk ditampilkan di tabel awal
    return render_template('result.html', results=results, comparison=comparison_stats, dist_plot=dist_plot, time_plot=time_plot, preview_data=preview_data)

if __name__ == '__main__':
    app.run(debug=True)