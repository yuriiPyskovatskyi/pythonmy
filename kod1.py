import arcpy
import os
import shutil

# Folder ze źródłowymi SHP
folder_shp = r"C:\Users\student\Downloads\Nowy folder\MyProject\2014_2261_SHP"
# Folder docelowy na przekształcone SHP
folder_new_shp = r"C:\Users\student\Downloads\Nowy folder\MyProject\2014_2261_SHPnew"
# Ścieżka do geobazy
arcpy.env.workspace = r"C:\Users\student\Downloads\Nowy folder\MyProject\MyProject.gdb"

# Pomocnicza funkcja czyszcząca nazwę
def sanitize_name(name):
    allowed = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_"
    cleaned = ''.join(c if c in allowed else '_' for c in name)
    if cleaned and cleaned[0].isdigit():
        cleaned = "fc_" + cleaned
    return cleaned

# Krok 1: Kopiowanie i zmiana nazw plików SHP
for file in os.listdir(folder_shp):
    if "sr.lock" not in file:
        name, ext = os.path.splitext(file)
        # Nowa nazwa pliku: dodaj "2014_" i zamień "." na "_"
        new_name = "2014_" + name.replace(".", "_") + ext
        source_path = os.path.join(folder_shp, file)
        target_path = os.path.join(folder_new_shp, new_name)
        shutil.copy(source_path, target_path)

# Krok 2: Eksport plików do geobazy
for new_file in os.listdir(folder_new_shp):
    name, ext = os.path.splitext(new_file)
    if ext.lower() == ".shp":
        input_path = os.path.join(folder_new_shp, new_file)
        output_name = sanitize_name(name)  # bez rozszerzenia
        try:
            print(f"Eksportuję: {input_path} → {output_name}")
            arcpy.conversion.ExportFeatures(
                in_features=input_path,
                out_features=output_name
            )
        except Exception as e:
            print(f"Błąd przy {new_file}: {e}")

print("Koniec")