import os
import json
from pathlib import Path
import pandas as pd

# ====================== CONFIGURAZIONE & PERCORSI =================================

#funzione per caricare parametri
# functie de incarcare parametri 
def carica_parametri(path_parametri: Path) -> dict:
    with open(path_parametri, "r", encoding="utf-8") as f:
        return json.load(f)

#functie securizare mapa
def sicura_cartella(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p


# extensiile din parametri
def estrazione_da_parametri(cfg: dict) -> str:
    ext = cfg.get("Extension_end", "csv")
    return ext


def trovare_ultimo_file(folder:Path, pattern: str, ext: str) -> Path | None:
    "trova il file piu `recente ` in base al nome (ordinamento lessicografico)"
    "nella cartella `folder` che contiene `pattern` e termina con `ext` . "
    if not folder.is_dir():
        return None
    candidati = [
        p for p in folder.iterdir()
        if p.is_file() and pattern in p.name and p.name.lower().endswith(ext.lower())
    ]
    if not candidati:
        return None
    candidati.sort(key=lambda p: p.name) # cu timesstamp de la nume, ultimul e cel mai recent
    return candidati[-1]

# ===============---- FUNCTII EXISTENTI ==============================

# incarca automat csv, citeste un csv 
# citeste csv indiferent daca primul rand este `sep` sau direct headeru
def load_csv_auto(path: Path) -> pd.DataFrame:
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        first_line = f.readline().lower()

    sep = ','
    skip = 0
    if first_line.startswith('sep='):
        sep = first_line.strip().split('=')[1]
        skip = 1

    try:
        return pd.read_csv(path, sep=sep, skiprows=skip, encoding='utf-8')
    except Exception:
        return pd.read_csv(path, sep=sep, skiprows=skip, encoding='latin1', on_bad_lines="skip")

#il cuore
def confronto_csv(firstFile_path: Path, secondFile_path: Path):
    try:
        if not firstFile_path.exists():
            print(f"Errore: il file1 {firstFile_path} non esiste!")
            return
        if not secondFile_path.exists():
            print(f"Errore: il file2 {secondFile_path} non esitse!")
            return

        #incarcam
        dfFirst = load_csv_auto(firstFile_path)
        dfSecond = load_csv_auto(secondFile_path)

        #numele/denumirea la headeruri
        nameFile1 = firstFile_path.name
        nameFile2 = secondFile_path.name

        #afisare headeruri la fisier1
        print(f"\nHeader file1\n {nameFile1}")
        print(list(dfFirst.columns))

        #afisare headeruri la fisier2
        print(f"\nHeader file2\n {nameFile2}")
        print(list(dfSecond.columns))

        #afisare numarul coloanelor
        print("\nNumero fi colonne: ", len(dfFirst.columns), "vs", len(dfSecond.columns))

        #seturi de coloane
        set1 = set(dfFirst)
        set2 = set(dfSecond)

        #afisam diferentele de coloane
        print("\nColonne presenti solo nel file 2 (<<):", list(set2 - set1))
        print("\nColonne presenti solo nel file 1 (<<):", list(set1 - set2))

        #comparare numarul de randuri
        print("\n ======= Confronto numero righe =========")
        print(f"{nameFile1}: {dfFirst.shape}")
        print(f"{nameFile2}: {dfSecond.shape}")

        print("\n ================== VISUALIZZA ========================")

        col1 = list(dfFirst.columns)
        col2 = list(dfSecond.columns)

        i = j = 0
        while i < len(col1) or j < len(col2):
            c1 = col1[i] if i < len(col1) else ""
            c2 = col2[j] if j < len(col2) else ""

            if i < len(col1) and j < len(col2) and c1 == c2:
                print(f"{c1:<60}{c2:<60}")
                i += 1
                j += 1
            elif j  < len(col2) and c2 not in set1:
                print(f"{'':<60} << {c2}")
                j += 1
            elif i < len(col1) and c1 not in set2:
                print(f">> {c1:<57}{''}")
                i += 1
            else:
                print(f"{c1:<60}{c2:<60}")
                i += 1
                j += 1
        print("=" * 120)
    except Exception as e:
        print(f"Errore imprevisto: {e}")


# generarea raport diferente
def generate_raport_diferente(f1: Path, f2: Path, nome_report: Path, titolo: str = ""):
    if not f1.exists() or not f2.exists():
        print("Errore: uno dei file non esiste!!")
        return

    #se incarca fisierele
    df1 = load_csv_auto(f1)
    df2 = load_csv_auto(f2)

    #incarcam liste de coloane
    col1 = list(df1.columns)
    col2 = list(df2.columns)

    set1 = set(col1)
    set2 = set(col2)

    nome_f1 = f1.name
    nome_f2  = f2.name

    with open(nome_report, "a", encoding="utf-8") as f:
        f.write("\n" + "=" * 120 + "\n")
        if titolo:
            f.write(titolo + "\n")

        f.write(f"{'File precedente / vecchio':<60}{'File attuale / nuovo':<60}\n")
        f.write(f"{nome_f1:<50} vs {nome_f2}\n")
        f.write("-" * 120 + "\n")

        i = j = 0
        while i < len(col1) or j < len(col2):
            c1 = col1[i] if i < len(col1) else ""
            c2 = col2[i] if i < len(col2) else ""

            if i < len(col1) and j < len(col2) and c1 == c2:
                line = f"{c1:<60}{c2:<60}"
                i += 1
                j += 1
            elif j < len(col2) and c2 not in set1:
                line = f">> {c1:<57}{''}"
                i += 1
            else:
                line = f"{c1:<60}{c2:<60}"
                i += 1
                j += 1

            f.write(line.rstrip() + "\n")
        f.write("-" * 120 + "\n")
        
# comparam toate fisierele
def confronto_tutte_files(files: list[Path], raport: Path = Path("report_confronti_CMDB.txt")):
    #resetare raportului                             
    raport.write_text("", encoding="utf-8")
    if len(files) % 2 !=0:
        print("La lista deve contenere copppie del file!")
        return

    for i in range (0, len(files), 2):
        generate_raport_diferente(
            files[i],
            files[i+1],
            raport,
            titolo=""
        )
    print("Report generato:", raport)



# ============================ OTIONAL: DIFERENTE DE RANDRUI (COLOANAE COMUNE) ===============================
def scrivere_confronti_righe(f_vecchio: Path, f_nuovo: Path, out_dir: Path, prefix: str):
    """
    fara cheie explicita - compara impreuna randurile pe coloana comune (-case sensitive).
    creaza doua fisiere optionale:
     - * _rows_added.csv
     - * _rows_removed.csv
    """
    df_old = load_csv_auto(f_vecchio)
    df_new = load_csv_auto(f_nuovo)

    comuni  = [c for c in df_old.columns if c in df_new.columns]
    if not comuni:
        print(f"[INFO] Nessuna colonna comune per {f_vecchio} vs {f_nuovo} --- confronto righe saltato")
        return

    A = df_old[comuni].fillna("").astype(str)
    B = df_new[comuni].fillna("").astype(str)

    #conversiunea fiecarui rand intr-un tuplu petntru set-diff
    setA = set(tuple(row) for row in A.to_numpy().tolist())
    setB = set(tuple(row) for row in B.to_numpy().tolist())

    added = list(setB - setA)
    removed = list(setA - setB)

    if added:
        pd.DataFrame(added, columns=comuni).to_csv(
            out_dir / f"{prefix}_rows_added.csv",
            index = False,
            encoding="utf-8"
        )
        print(f"[ROW_DIFF] Righe aggiunte: {len(added)} -> {out_dir / (prefix + '_rows_added.csv')}")
    else:
        print(f"[ROW_DIFF] Nessuna riga agiunta per {prefix}")

    if removed:
        pd.DataFrame(removed, columns=comuni).to_csv(
            out_dir / f"{prefix}_rows_removed.csv",
            index=False,
            encoding="utf-8"
        )
        print(f"[ROW-DIFF] Righe rimosse: {len(removed)} -> {out_dir / (prefix + '_rows_removed.csv')}") 
    else:
        print(f"[ROW-DIFF] Nessuna riga rimossa per {prefix}")




# -================================ INTEGRARE CU Parametri.json =======================================================
#def pregateste perechi din parametri.json
def prepara_coppie_da_parametri(cfg: dict) -> tuple[list[tuple[Path, Path, str]], Path]:
    """
    creaaza perechi (old, new, title) pentru: 
     - Classificazione software
     - Database Oracle
     - Inventario hardware
    utilizand Source_dir + Former_dir / Report_dir + Output_dir. 
    """
    SOURCE_DIR = Path(cfg["Source_dir"])
    REPORT_DIR = Path(cfg["Report_dir"])
    FORMER_DIR = Path(cfg["Former_dir"])

    # aliniat dupa stilul proiectuli: output al lunii curente
    OUTPUT_PATH = sicura_cartella(SOURCE_DIR / REPORT_DIR / cfg["Output_dir"])

    current_root = SOURCE_DIR / REPORT_DIR
    former_root =  SOURCE_DIR / FORMER_DIR
    ext = estrazione_da_parametri(cfg)


# mappingu pentru consolidarea datelor, maping!!!!!




    mapping = [
        ("CMDB_SW_Pattern",         "=== Asset software ===", "asset_software"),
        ("CMDB_Pattern",            "=== Asset Server (ALL) ===",          "asset_server"),
        ("CMDB_Database",            "=== Asset database ===",      "asset_database"),
        ( "PDL_Pattern",            "=== Asset Client (ALL) ===",      "asset_database")        
    ]


    ''' --> CMDB reports from parametr.json
 "CMDB_Pattern": "Asset Server (ALL)",
 "CMDB_SW_Pattern": "Asset Software",
 "CMDB_Database": "Asset Database",
 "PDL_Pattern": "Asset Client (ALL)",
'''
    perechi: list[tuple[Path, Path, str]] = []
# perechi -- coppie
    for key, titolo, _slug in mapping:
        pattern = cfg.get(key, "")
        if not pattern:
            print(f"[AVVISO] Chiave mancante nel config: {key}")
            continue
        f_old = trovare_ultimo_file(former_root, pattern, ext)
        f_new = trovare_ultimo_file(current_root, pattern, ext)

        if not f_old:
            print(f"[ERRORE] File vechio non trovato per pattern ={pattern} in {former_root}")
        if not f_new:
            print(f"[ERRORE] File vechio non trovato per pattern ={pattern} in {current_root}") 

        if f_new and f_old:
            perechi.append((f_old, f_new, titolo))
            print(f"[OK] {titolo} \n  old: {f_old}\n new: {f_new}")

    raporto_nome = f"raport_dif9ferencies_{cfg['Former_dir']}_vs_{cfg['Report_dir']}.txt"
    raporto_path = OUTPUT_PATH / raporto_nome

    return perechi, raporto_path

def main(path_parametri: Path = Path("Parametri.json"), scrivi_rowdiff: bool = False):
    cfg = carica_parametri(path_parametri)
    perechi, report_path = prepara_coppie_da_parametri(cfg)

    #comparare in console (header & info)
    for (f_old, f_new, titolo) in perechi:
        print("\n" + titolo)
        confronto_csv(f_old, f_new)

    #report consolidat
    fisiere: list[Path] = []
    for (f_old, f_new, _titolo) in perechi:
        fisiere.extend([f_old, f_new])

    if fisiere:
        confronto_tutte_files(fisiere, raport=report_path)
    else:
        print("non esistono coppie valide per la generazione del report!..")

    # optionale : diferente di randuri pe coloane comune (salvate in OUTPUT_PATH)
    if scrivi_rowdiff:  
        SOURCE_DIR = Path(cfg["Source_dir"])
        REPORT_DIR = Path(cfg["Report_dir"])
        OUTPUT_PATH = sicura_cartella(SOURCE_DIR / REPORT_DIR / cfg["Output_dir"])
        for (f_old, f_new, titolo) in perechi:
            #prefix curatit pentru fisierele csv de difff
            prefix = f"{f_old.stem}__vs__{f_new.stem}"
            scrivere_confronti_righe(f_old, f_new, OUTPUT_PATH, prefix)

if __name__ == "__main__":
    main()