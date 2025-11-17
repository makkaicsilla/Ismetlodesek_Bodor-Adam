import os
import re
import csv
from collections import defaultdict, Counter

# ===============================
# Beállítások
# ===============================
min_length = 3  # minimum szóhossz
max_length = 50 # maximum szóhossz

# ===============================
# Mappa beállítása a szkripthez
# ===============================
script_dir = os.path.dirname(os.path.abspath(__file__))
input_file = os.path.join(script_dir, "osszefuzott_clean_nopunct.txt")
output_file = os.path.join(script_dir, "ismetlodok.csv")

print("1. Ellenőrzés: Bemeneti fájl keresése...")
if not os.path.exists(input_file):
    raise FileNotFoundError(f"Nem találom az osszefuzott.txt fájlt ebben a mappában: {script_dir}")
print(f" - Bemeneti fájl megtalálva: {input_file}")

print("2. Fájl beolvasása és szegmensek elkülönítése, metajelölések kihagyása...")
with open(input_file, "r", encoding="utf-8") as f:
    text = f.read()

segments = {}
current_header = None
for line in text.splitlines():
    if line.startswith("===") and line.endswith("==="):
        current_header = line.strip("= ").strip()
        segments[current_header] = []
    elif line.strip().startswith("<") and line.strip().endswith(">"):
        continue
    elif current_header:
        segments[current_header].append(line.strip())
print(f" - Szegmensek száma: {len(segments)}")

print("3. Tokenizálás...")
tokenized_segments = {
    header: re.findall(r"\w+", " ".join(content).lower())
    for header, content in segments.items()
}
print(" - Tokenizált szegmensek elkészítve.")

print("4. Tokenek összefűzése és szegmenshatárok meghatározása...")
all_tokens = []
segment_boundaries = []
for header, tokens in tokenized_segments.items():
    start_index = len(all_tokens)
    all_tokens.extend(tokens)
    end_index = len(all_tokens)
    segment_boundaries.append((header, start_index, end_index))
print(f" - Összes token száma: {len(all_tokens)}")
print(f" - Szegmenshatárok beállítva.")

print("5. Ismétlődő szókapcsolatok keresése...")
phrase_counts = Counter()
phrase_segments = defaultdict(set)

for length in range(min_length, max_length + 1):
    for i in range(len(all_tokens) - length + 1):
        phrase = tuple(all_tokens[i:i + length])
        phrase_counts[phrase] += 1
        for header, start, end in segment_boundaries:
            if start <= i < end:
                phrase_segments[phrase].add(header)
                break
print(f" - Talált {len(phrase_counts)} különböző szókapcsolatot.")

print("6. Többször előforduló szókapcsolatok szűrése...")
repeated_phrases = {p: c for p, c in phrase_counts.items() if c > 1}
print(f" - Többször előforduló szókapcsolatok száma: {len(repeated_phrases)}")

print("7. Leghosszabb változatok kiválasztása...")
final_phrases = {}
sorted_phrases = sorted(repeated_phrases.keys(), key=lambda x: (-len(x), x))

for phrase in sorted_phrases:
    if not any(
        len(phrase) < len(longer) and
        all(w in longer for w in phrase)
        for longer in final_phrases
    ):
        final_phrases[phrase] = repeated_phrases[phrase]
print(f" - Kiválasztott leghosszabb szókapcsolatok száma: {len(final_phrases)}")

print("8. Eredmény mentése CSV fájlba...")
with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["phrase", "count", "length", "segments"])
    for phrase, count in sorted(final_phrases.items(), key=lambda x: (-x[1], -len(x[0]))):
        length = len(phrase)
        segs = sorted(phrase_segments[phrase])
        writer.writerow([" ".join(phrase), count, length] + segs)

print(f"Kész! Az eredmény itt található: {output_file}")
