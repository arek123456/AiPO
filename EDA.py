from pathlib import Path
from collections import Counter, defaultdict
from PIL import Image
import pandas as pd
import matplotlib.pyplot as plt
import hashlib

# 1. KONFIGURACJA
DATASET_PATH = Path("data/POLLEN73S")
EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}

# 2. WCZYTANIE OBRAZÓW
image_paths = [
    p for p in DATASET_PATH.rglob("*")
    if p.is_file() and p.suffix.lower() in EXTENSIONS
]

print(f"Liczba obrazów: {len(image_paths)}")

# 3. ANALIZA OBRAZÓW
rows = []
hashes = defaultdict(list)
errors = []

for path in image_paths:
    try:
        with Image.open(path) as img:
            width, height = img.size
            image_format = img.format

        # katalog nadrzędny oznacza klasę
        label = path.parent.name

        file_hash = hashlib.sha256(path.read_bytes()).hexdigest()
        hashes[file_hash].append(str(path))

        rows.append({
            "plik": str(path),
            "klasa": label,
            "szerokosc": width,
            "wysokosc": height,
            "rozdzielczosc": f"{width}x{height}",
            "format": image_format
        })

    except Exception as e:
        print(f"Błąd odczytu {path}: {e}")
        errors.append(str(path))

df = pd.DataFrame(rows)

print("\nPROBLEMY Z PLIKAMI")
print("Liczba nieczytelnych obrazów:", len(errors))

if df.empty:
    raise ValueError("Nie znaleziono poprawnych obrazów.")

# 4. PODSTAWOWE STATYSTYKI
print("\nPODSTAWOWE STATYSTYKI")
print("Liczba obrazów:", len(df))
print("Liczba klas:", df["klasa"].nunique())
class_counts = df["klasa"].value_counts()
print("\nRozkład klas:")
print(class_counts.to_string())
class_percentages = (class_counts / len(df) * 100).round(2)
print("\nProcentowy rozkład klas:")
print(class_percentages.to_string())
print("\nNajmniejsza klasa:", class_counts.min())
print("Największa klasa:", class_counts.max())

imbalance_ratio = class_counts.max() / class_counts.min()

print("Współczynnik niezbalansowania:",
      round(imbalance_ratio, 2))

# 5. ROZDZIELCZOŚCI
print("\nROZDZIELCZOŚCI")
print(df["rozdzielczosc"].value_counts().to_string())
print("\nMinimalna szerokość:", df["szerokosc"].min())
print("Maksymalna szerokość:", df["szerokosc"].max())
print("Minimalna wysokość:", df["wysokosc"].min())
print("Maksymalna wysokość:", df["wysokosc"].max())

# 5A. FORMATY OBRAZÓW
print("\nFORMATY OBRAZÓW")
print(df["format"].value_counts().to_string())

# 5B. ROZRZUT ROZDZIELCZOŚCI OBRAZÓW
fig, ax = plt.subplots(figsize=(10, 6))

ax.scatter(
    df["szerokosc"],
    df["wysokosc"],
    alpha=0.35,
    color="darkorange",
    edgecolors="none"
)

ax.set_title(
    "POLLEN73S - rozkład rozdzielczości obrazów",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Szerokość [px]")
ax.set_ylabel("Wysokość [px]")
ax.grid(True, linestyle="--", alpha=0.5)
plt.tight_layout()
plt.savefig("pollen73s_rozrzut_rozdzielczosci.png", dpi=200, bbox_inches="tight")
plt.show()
plt.close()

# 6. DUPLIKATY
duplicate_groups = {
    h: paths
    for h, paths in hashes.items()
    if len(paths) > 1
}

duplicate_count = sum(
    len(paths) - 1
    for paths in duplicate_groups.values()
)

print("\nDUPLIKATY")
print("Liczba nadmiarowych identycznych plików:", duplicate_count)
print("\nLISTA ZDUPLIKOWANYCH PLIKÓW")

if duplicate_groups:
    for i, (file_hash, paths) in enumerate(duplicate_groups.items(), 1):
        print(f"\nDuplikat nr {i}:")
        for path in paths:
            print(" -", Path(path).name)
            print("   Ścieżka:", path)
else:
    print("Nie znaleziono duplikatów.")

# 6A. WYKRYWANIE WYCIEKÓW MIĘDZY PODZIAŁAMI
print("\nWYCIEKI MIĘDZY PODZIAŁAMI")
split_hashes = defaultdict(set)

for file_hash, paths in hashes.items():
    for path in paths:
        parts = [part.lower() for part in Path(path).parts]
        for split in ["train", "validation", "val", "test"]:
            if split in parts:
                split_hashes[file_hash].add(split)
                break

leakages = {
    h: splits
    for h, splits in split_hashes.items()
    if len(splits) > 1
}

print("Liczba duplikatów między podziałami:",
      len(leakages))

# 7. WYKRES ROZKŁADU KLAS
plt.figure(figsize=(16, 6))
class_counts.plot(kind="bar")
plt.title("POLLEN73S - rozkład klas")
plt.xlabel("Klasa")
plt.ylabel("Liczba obrazów")
plt.xticks(rotation=90)
plt.tight_layout()
plt.savefig("pollen73s_rozklad_klas.png", dpi=200)
plt.show()

# 8. PRZYKŁADOWE OBRAZY
sample = df.sample(n=min(9, len(df)), random_state=42)
fig, axes = plt.subplots(3, 3, figsize=(12, 12))

# Główny tytuł wykresu
fig.suptitle(
    "POLLEN73S - Przykładowe obrazy z datasetu",
    fontsize=18,
    fontweight="bold",
    y=0.98
)

for ax in axes.flat:
    ax.axis("off")
for ax, (_, row) in zip(axes.flat, sample.iterrows()):
    with Image.open(row["plik"]) as img:
        ax.imshow(img.convert("RGB"))

    # Nazwa klasy i rozdzielczość obrazu
    ax.set_title(
        f"Klasa: {row['klasa']}\n"
        f"Rozdzielczość: {row['szerokosc']} x {row['wysokosc']} px",
        fontsize=10,
        pad=10
    )

    ax.axis("off")

plt.tight_layout(rect=[0, 0, 1, 0.95])
plt.savefig("pollen73s_przyklady.png", dpi=200, bbox_inches="tight")
plt.show()

# 9. EKSPORT WYNIKÓW
class_summary = (class_counts.rename_axis("klasa").reset_index(name="liczba_obrazow"))
class_summary["procent"] = (class_summary["liczba_obrazow"] / len(df) * 100)
with pd.ExcelWriter("POLLEN73S_EDA.xlsx", engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Obrazy", index=False)
    class_summary.to_excel(writer, sheet_name="Klasy", index=False)

print("\nAnaliza EDA zakończona.")

# 10. ANALIZA LITERATURY I STRUKTURY PODZIAŁU ZBIORU POLLEN73S
print("""
ANALIZA LITERATURY I STRUKTURY PODZIAŁU ZBIORU POLLEN73S

1. WYNIKI REFERENCYJNE Z LITERATURY

W celu określenia punktu odniesienia dla eksperymentów
przeanalizowano wyniki badań naukowych dotyczących
klasyfikacji obrazów ze zbioru POLLEN73S.

Główna publikacja:
Astolfi et al. (2020), POLLEN73S: An image dataset for
pollen grains classification, Ecological Informatics,
60, 101165.

DOI: https://doi.org/10.1016/j.ecoinf.2020.101165

W publikacji przedstawiono wyniki klasyfikacji ośmiu
architektur CNN, wykorzystując cztery podstawowe metryki:
Precision, F1-Score, Accuracy oraz Recall.

Najlepsze wyniki uzyskano dla architektury DenseNet-201,
natomiast ResNet-50 osiągnął nieco niższe rezultaty.

Wyniki dla DenseNet-201 (batch size = 12):
- Precision: 95,7%.
- F1-Score: 96,4%.
- Accuracy: 95,8%.
- Recall: 95,7%.

Wyniki dla ResNet-50 (batch size = 12):
- Precision: 94,0%.
- F1-Score: 95,0%.
- Accuracy: 95,0%.
- Recall: 94,0%.

Metoda ewaluacji: 5-krotna walidacja krzyżowa
(5-fold cross-validation), w której każda iteracja
wykorzystywała 80% danych do treningu i 20% do testowania.

2. ANALIZA OFICJALNEGO PODZIAŁU DANYCH

Na podstawie przyjętej organizacji zbioru POLLEN73S
nie zidentyfikowano gotowych, odrębnych podzbiorów
treningowego, walidacyjnego i testowego wraz ze stałym
podziałem.

W publikacji Astolfi et al. (2020) zastosowano
5-krotną walidację krzyżową (5-fold cross-validation).

W związku z tym na potrzeby niniejszego projektu konieczne
jest samodzielne przygotowanie podziału danych na trzy
podzbiory:

- Train - zbiór treningowy, wykorzystywany do uczenia modelu.
- Validation - zbiór walidacyjny, wykorzystywany do
  monitorowania procesu uczenia i doboru hiperparametrów.
- Test - zbiór testowy, wykorzystywany wyłącznie do
  końcowej oceny jakości modelu.

Podział zostanie wykonany z wykorzystaniem stałego ziarna
losowości (RANDOM_SEED = 42), co zapewni powtarzalność
eksperymentów.

Planowana proporcja podziału:
- Train: 70%.
- Validation: 15%.
- Test: 15%.

Zaleca się zastosowanie podziału stratyfikowanego
(stratified split), który zachowuje zbliżone proporcje
poszczególnych klas we wszystkich podzbiorach.

Przed wykonaniem podziału zostanie usunięta jedna
nadmiarowa kopia identycznego obrazu wykryta podczas
analizy duplikatów.

3. ANALIZA DUPLIKATÓW

W celu sprawdzenia jakości danych przeprowadzono analizę
identycznych obrazów z wykorzystaniem algorytmu SHA-256.

Wynik analizy:

W zbiorze POLLEN73S wykryto jeden nadmiarowy identyczny
plik. Duplikat znajduje się w klasie mimosa_ditans.

Zidentyfikowane pliki:
- mimosa_ditans (23).jpg
- mimosa_ditans (25).jpg

Obrazy posiadają różne nazwy, jednak ich zawartość jest
identyczna, co potwierdzono za pomocą identycznych sum
kontrolnych SHA-256.

Wniosek:

W zbiorze występuje jeden nadmiarowy duplikat. Nie powoduje
on utraty żadnej klasy, jednak jego pozostawienie mogłoby
prowadzić do wielokrotnego uwzględnienia tego samego obrazu
podczas treningu lub do zawyżenia wyników ewaluacji,
gdyby kopie znalazły się w różnych podzbiorach.

W związku z tym przyjęto decyzję o usunięciu jednego
z dwóch identycznych plików przed wykonaniem podziału
danych na train, validation i test.

Pozostawiony zostanie jeden egzemplarz obrazu, dzięki czemu
zbiór nie będzie zawierał wykrytego duplikatu.

4. ANALIZA KONIECZNOŚCI ZASTOSOWANIA SPECJALNEGO
PODZIAŁU DANYCH

Przed wykonaniem podziału przeanalizowano, czy charakter
zbioru POLLEN73S wymaga zastosowania podziału grupowego
(group split), np. według pacjenta, osoby, sekwencji,
nagrania, obiektu lub lokalizacji.

Charakterystyka zbioru:

- POLLEN73S jest zbiorem obrazów ziaren pyłku
  przeznaczonym do zadania klasyfikacji obrazów.
- Pojedynczy obraz przedstawia ziarno pyłku.
- W dostępnych danych nie zidentyfikowano jednoznacznych
  identyfikatorów pacjentów, osób, lokalizacji ani innych
  jednostek grupujących obserwacje.
- Nie ma zatem wystarczających podstaw, aby bezpośrednio
  zastosować podział grupowy według konkretnego
  identyfikatora obiektu.

Potencjalne ryzyko wycieku danych (data leakage):

Istnieje możliwość, że ten sam obiekt, np. ziarno pyłku
lub preparat mikroskopowy, został sfotografowany
wielokrotnie przy różnych kątach, ustawieniach oświetlenia
lub powiększeniach.

W takiej sytuacji podobne obrazy mogłyby trafić do różnych
podzbiorów, co prowadziłoby do zawyżenia wyników ewaluacji
modelu.

Wniosek:

Ze względu na brak jednoznacznych identyfikatorów grup
planowane jest zastosowanie podziału stratyfikowanego
z ustalonym ziarnem losowości. Dodatkowo należy zweryfikować
podobieństwo obrazów i sprawdzić, czy nie występują
potencjalne zależności między podzbiorami.
""")