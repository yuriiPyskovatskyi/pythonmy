import arcpy
import os
import shutil
from pathlib import Path

# ------------------------------------------------------------------
# ŚCIEŻKI
# ------------------------------------------------------------------
folder_shp     = r"C:\Users\student\Downloads\Nowy folder\MyProject\2014_2261_SHP"
folder_new_shp = r"C:\Users\student\Downloads\Nowy folder\MyProject\2014_2261_SHPnew"  # tu się skopiuje z nowymi nazwami
gdb_path       = r"C:\Users\student\Downloads\Nowy folder\MyProject\MyProject.gdb"

# Ustawienie środowiska
arcpy.env.workspace = gdb_path
arcpy.env.overwriteOutput = True

# ------------------------------------------------------------------
# 1. UTWÓRZ FOLDER JEŚLI NIE ISTNIEJE
# ------------------------------------------------------------------
Path(folder_new_shp).mkdir(parents=True, exist_ok=True)
print(f"Folder roboczy: {folder_new_shp}")

# ------------------------------------------------------------------
# 2. FUNKCJA CZYSZCZĄCA NAZWĘ
# ------------------------------------------------------------------
def sanitize_name(name: str) -> str:
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
    cleaned = ''.join(c if c in allowed else '_' for c in name)
    while "__" in cleaned:
        cleaned = cleaned.replace("__", "_")
    cleaned = cleaned.strip("_")
    if cleaned and cleaned[0].isdigit():
        cleaned = "fc_" + cleaned
    if len(cleaned) > 64:
        cleaned = cleaned[:64].rstrip("_")
    return cleaned or "brak_nazwy"

# ------------------------------------------------------------------
# 3. KOPIOWANIE PLIKÓW Z NOWĄ NAZWĄ
# ------------------------------------------------------------------
print("\nKROK 1 – Kopiowanie i zmiana nazw")
for file in os.listdir(folder_shp):
    if file.lower().startswith("sr.lock"):
        continue

    ext = os.path.splitext(file)[1].lower()
    if ext not in {'.shp', '.shx', '.dbf', '.prj', '.cpg', '.sbn', '.sbx'}:
        continue

    src = os.path.join(folder_shp, file)
    name_only = os.path.splitext(file)[0]
    new_name = "2014_" + name_only.replace(".", "_") + ext
    dst = os.path.join(folder_new_shp, new_name)

    try:
        shutil.copy2(src, dst)
        print(f"  {file} → {new_name}")
    except Exception as e:
        print(f"  BŁĄD kopiowania {file}: {e}")

# ------------------------------------------------------------------
# 4. IMPORT DO GEOBAZY – UNIWERSALNA WERSJA (działa wszędzie)
# ------------------------------------------------------------------
print("\nKROK 2 – Import do geobazy")
sukces = 0
bledy = []

for shp_file in os.listdir(folder_new_shp):
    if not shp_file.lower().endswith(".shp"):
        continue

    shp_path = os.path.join(folder_new_shp, shp_file)
    base_name = os.path.splitext(shp_file)[0]
    safe_name = sanitize_name(base_name)

    # unikamy duplikatów
    final_name = safe_name
    i = 1
    while arcpy.Exists(os.path.join(gdb_path, final_name)):
        final_name = f"{safe_name}_{i}"
        i += 1

    print(f"  {shp_file} → {final_name}")

    try:
        # TA WERSJA DZIAŁA NA WSZYSTKICH WERSJACH ArcGIS Pro
        arcpy.FeatureClassToFeatureClass_conversion(
            in_features=shp_path,
            out_path=gdb_path,        # folder (geobaza)
            out_name=final_name       # nazwa FC
        )
        sukces += 1
    except arcpy.ExecuteError:
        msg = arcpy.GetMessages(2)
        print(f"  BŁĄD ArcPy: {msg}")
        bledy.append(shp_file)
    except Exception as e:
        print(f"  NIEOCZEKIWANY BŁĄD: {e}")
        bledy.append(shp_file)

# ------------------------------------------------------------------
# 5. PODSUMOWANIE
# ------------------------------------------------------------------
print("\n" + "="*60)
print(f"GOTOWE! Zaimportowano: {sukces} feature class")
if bledy:
    print(f"Nie udało się zaimportować {len(bledy)} plików:")
    for b in bledy:
        print(f"  → {b}")
else:
    print("WSZYSTKO poszło idealnie!")
print("="*60)
