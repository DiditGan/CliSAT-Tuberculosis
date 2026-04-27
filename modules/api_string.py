import requests
import pandas as pd
import io

def fetch_from_string_db(protein_list, species=9606, threshold=400):
    base_url = "https://string-db.org/api/tsv/network"
    identifiers = "%0d".join(protein_list)
    params = {
        "identifiers": identifiers,
        "species": species,
        "required_score": threshold,
        "caller_identity": "skripsi_mahasiswa_indonesia"
    }
    try:
        response = requests.post(base_url, data=params)
        if response.status_code == 200:
            csv_data = io.StringIO(response.text)
            df = pd.read_csv(csv_data, sep="\t")
            return df
        return None
    except Exception as e:
        print(f"Error: {e}")
        return None

def get_functional_enrichment(protein_list, species=9606):
    """
    Mengambil data analisis fungsional (Gene Ontology) dari STRING DB.
    """
    base_url = "https://string-db.org/api/json/enrichment"
    identifiers = "%0d".join(protein_list)
    
    params = {
        "identifiers": identifiers,
        "species": species,
        "caller_identity": "skripsi_mahasiswa_indonesia"
    }
    
    print(f"[API] Mengambil Data Enrichment untuk {len(protein_list)} protein...")
    
    try:
        response = requests.post(base_url, data=params)
        if response.status_code == 200:
            data = response.json()
            df = pd.DataFrame(data)
            # Hanya ambil kategori 'Process' (Biological Process) agar tidak kebanyakan
            # Filter: category == 'Process' (Gene Ontology Biological Process)
            if not df.empty and 'category' in df.columns:
                df_process = df[df['category'] == 'Process']
                # Urutkan berdasarkan significance (fdr terkecil = paling valid)
                return df_process.sort_values(by='fdr').head(10) # Ambil Top 10
            return df.head(10)
        else:
            return None
    except Exception as e:
        print(f"[API] Error Enrichment: {e}")
        return None