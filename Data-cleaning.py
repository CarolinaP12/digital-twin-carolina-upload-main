import pandas as pd
from pathlib import Path

# 1. Pfade definieren
BASE_DIR = Path(__file__).resolve().parent
LOGS_DIR = BASE_DIR / "logs"

# Dynamisch die NEUESTE "combined_events_*.csv" Datei finden
try:
    # Sucht nach allen Dateien, die dem Muster entsprechen
    event_logs = list(LOGS_DIR.glob("combined_events_*.csv"))
    
    if not event_logs:
        raise FileNotFoundError("Keine passenden Log-Dateien im 'logs'-Ordner gefunden!")
    
    # Sortiert die Dateien nach dem Änderungsdatum (die neueste kommt ganz nach hinten)
    file_path = max(event_logs, key=lambda p: p.stat().st_mtime)
    
    print(f"🔄 Automatisch neueste Datei geladen: {file_path.name}")

except Exception as e:
    print(f"\n❌ FEHLER bei der Dateisuche: {e}")
    exit()

# CSV extrem robust einlesen
try:
    with open(file_path, mode='r', encoding='utf-8', errors='replace') as f:
        df = pd.read_csv(f, sep=',') # Hinweis: run_all.sh nutzt standardmäßig Kommas (,) beim Header!
    
    # Falls Excel die Datei doch mal mit Semikolon überschrieben hat, fangen wir das ab
    if len(df.columns) == 1 and ';' in df.columns[0]:
        with open(file_path, mode='r', encoding='utf-8', errors='replace') as f:
            df = pd.read_csv(f, sep=';')
            
    # Komplett leere Zeilen sofort entfernen
    df = df.dropna(how='all')
    
    # case_id wieder in echte Ganzzahlen (int) umwandeln
    if 'case_id' in df.columns:
        df['case_id'] = df['case_id'].astype(int)
    
    print(f"Ursprüngliche Einträge (ohne Leerzeilen): {len(df)}")
    
except Exception as e:
    print(f"\n❌ FEHLER beim Einlesen der Datei: {e}")
    exit()

# 2. Filter-Logik: Zähle die einzigartigen Events pro Case
def has_exactly_8_unique_events(group):
    return group['event'].nunique() == 8

# Filter anwenden
df_cleaned = df.groupby('case_id').filter(has_exactly_8_unique_events).copy()

print(f"Bereinigte Einträge: {len(df_cleaned)}")
print(f"Gelöschte Zeilen: {len(df) - len(df_cleaned)}")

# 3. Gesamtprozesszeit NUR in die "Second Arm - End"-Zeile schreiben
print("Berechne totale Prozesszeit für die End-Events...")

df_cleaned['total_process_time_ms'] = None

for case, group in df_cleaned.groupby('case_id'):
    start_row = group[group['event'] == 'Arrive - Start']
    end_row = group[group['event'].str.contains('Second Arm - End', na=False)]
    
    if not start_row.empty and not end_row.empty:
        total_time = end_row['time_ms'].values[0] - start_row['time_ms'].values[0]
        end_index = end_row.index[0]
        df_cleaned.at[end_index, 'total_process_time_ms'] = total_time

# 4. DYNAMISCHER DATEINAME (Timestamp exakt spiegeln)
# Wir übernehmen den Zeitstempel direkt von der eingelesenen Datei
name_parts = file_path.stem.split("_")
timestamp = f"{name_parts[-2]}_{name_parts[-1]}"
new_filename = f"cleaned_Data_{timestamp}.csv"
output_path = LOGS_DIR / new_filename

# 5. Speichern
df_cleaned.to_csv(output_path, index=False, sep=';', encoding='utf-8')
print(f"Saubere Daten mit Prozesszeit gespeichert unter: '{output_path}' 🎉")