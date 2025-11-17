import pandas as pd
import re
from collections import defaultdict
import itertools

# --- Fájl beolvasása ---
# A szkript most már az 'ismetlodok1.xlsx' fájlt keresi.
try:
    df = pd.read_excel("ismetlodok1.xlsx")
except FileNotFoundError:
    print("Az 'ismetlodok1.xlsx' fájl nem található! Győződj meg róla, hogy a szkript ugyanabban a mappában van, mint az adatfájl.")
    exit()
except Exception as e:
    print(f"Hiba történt az Excel fájl beolvasása közben: {e}")
    exit()

# --- Alapbeállítások ---
phrase_col = "phrase"
source_cols = [f"_{i}" for i in range(1, 13)]  # _1-től _12-ig

# Ellenőrzés, hogy a szükséges oszlopok léteznek-e
missing = [c for c in [phrase_col] + source_cols if c not in df.columns]
if missing:
    raise ValueError(f"Hiányzó oszlop(ok) az Excel fájlban: {missing}")

# --- Segédfüggvény tokenizáláshoz ---
_token_re = re.compile(r"\w+", flags=re.UNICODE)
def tokenize(text):
    """Szöveget tokenek (szavak) listájává alakít."""
    if pd.isna(text):
        return []
    return _token_re.findall(str(text).lower())

# --- Adatfeldolgozás ---
co_occurrences = defaultdict(int)
pair_token_weights = defaultdict(int)

# Végigmegyünk a táblázat minden során
for _, row in df.iterrows():
    phrase = row[phrase_col]
    # Megszámoljuk a tokeneket az aktuális frázisban
    num_tokens_in_phrase = len(tokenize(phrase))

    # Kigyűjtjük a forrásokat az adott sorból, az üreseket kihagyjuk
    sources = [s for s in row[source_cols].dropna().unique()]

    # Ha van legalább két forrás, létrehozzuk a párokat
    if len(sources) >= 2:
        for a, b in itertools.combinations(sources, 2):
            # A párokat rendezzük, hogy (A,B) és (B,A) ugyanaz legyen
            pair = tuple(sorted((a, b)))
            
            # Növeljük a közös előfordulások számát
            co_occurrences[pair] += 1
            
            # Hozzáadjuk az aktuális frázis tokenszámát a párhoz tartozó súlyhoz
            pair_token_weights[pair] += num_tokens_in_phrase

# --- Eredmények összeállítása és mentése ---
edge_list = []
for (src, tgt), co_count in co_occurrences.items():
    # A párhoz tartozó összesített tokensúlyt is lekérjük
    token_weight = pair_token_weights.get((src, tgt), 0)
    edge_list.append([src, tgt, int(token_weight), int(co_count)])

# DataFrame létrehozása és mentése CSV-be
edge_df = pd.DataFrame(edge_list, columns=["Source", "Target", "Weight_tokens", "Co_occurrences"])
edge_df.to_csv("kapcsolatok.csv", index=False)

print("A 'kapcsolatok.csv' fájl sikeresen létrejött az Excel fájl alapján.")