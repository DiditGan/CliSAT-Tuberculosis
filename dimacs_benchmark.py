import os
import time
import networkx as nx

# Import class CliSATSolver dari file clisat.py abang
from modules.clisat import CliSATSolver 

# Menyimpan nilai aktual (Ground Truth)
EXPECTED_OMEGA = {
    "C125.9.clq.txt": 34,
    "brock200_2.clq.txt": 12,
    "keller4.clq.txt": 11,
    "brock200_4.clq.txt": 17,
    "p_hat300-2.clq.txt": 25
}

def run_benchmark_on_file(filepath, filename):
    nodes = 0
    edges = 0
    
    # Inisialisasi graf kosong menggunakan NetworkX
    my_graph = nx.Graph()
    
    try:
        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                # Cek Header
                if line.startswith('p edge') or line.startswith('p col'):
                    parts = line.split()
                    nodes = int(parts[2])
                    edges = int(parts[3])
                    # Tambahkan semua node
                    my_graph.add_nodes_from(range(1, nodes + 1))
                    
                # Cek Sisi (Edge)
                elif line.startswith('e'):
                    parts = line.split()
                    u = int(parts[1])
                    v = int(parts[2])
                    # Tambahkan sisi (edge)
                    my_graph.add_edge(u, v)

        # Eksekusi Algoritma CliSAT
        solver = CliSATSolver(my_graph)
        result = solver.solve()
        
        # Ambil nilai ukuran (size) dan waktu (time)
        clisat_omega = result["size"]
        duration_in_seconds = result["time"]

        # Ambil nilai aktual untuk perbandingan
        expected = str(EXPECTED_OMEGA.get(filename, "?"))

        # Cetak baris tabel
        print(f"{filename:<20} | {nodes:<10} | {expected:<15} | {clisat_omega:<15} | {duration_in_seconds:<15.4f}")

    except Exception as e:
        print(f"[!] Error saat memproses {filename}: {e}")

def main():
    # Arahkan ke folder data lokal abang
    folder_path = os.path.join("data", "dimacs")
    
    print("\nMemeriksa dataset DIMACS lokal...")
    
    if not os.path.exists(folder_path):
        print(f"[!] Folder '{folder_path}' tidak ditemukan.")
        print("[!] Silakan buat folder tersebut dan masukkan file datanya.")
        return
        
    valid_filepaths = []
    # Mengecek apakah file ada di folder
    for filename in EXPECTED_OMEGA.keys():
        filepath = os.path.join(folder_path, filename)
        if os.path.exists(filepath):
            valid_filepaths.append((filepath, filename))
        else:
            print(f"[-] File {filename} tidak ditemukan di folder lokal. (Diabaikan)")

    if not valid_filepaths:
        print("[!] Tidak ada satupun file dataset yang cocok untuk diuji.")
        return

    print("\n" + "=" * 85)
    print(f"{'Dataset':<20} | {'Nodes':<10} | {'Expected (ω)':<15} | {'CliSAT (ω)':<15} | {'Time (Seconds)':<15}")
    print("=" * 85)

    # Jalankan evaluasi
    for filepath, filename in valid_filepaths:
        run_benchmark_on_file(filepath, filename)
        
    print("=" * 85)

if __name__ == "__main__":
    main()