import os
import hashlib
import imagehash
import pandas as pd
from datasets import load_dataset
from PIL import Image

SEED = 42
os.makedirs("splits", exist_ok=True)
os.makedirs("data/sample", exist_ok=True)

print("Pobieranie zbioru Beans (ibean)...")
ds = load_dataset("AI-Lab-Makerere/beans")
label_names = ds["train"].features["labels"].names

records = []
raw_missing_images = 0
raw_missing_labels = 0
corrupted_images = 0

for split_name in ["train", "validation", "test"]:
    split_data = ds[split_name]
    ids = []
    sample_counts = {name: 0 for name in label_names}

    for idx, item in enumerate(split_data):
        img = item.get("image")
        label_id = item.get("labels")

        # 1. Weryfikacja braków bezpośrednio na surowych danych źródłowych
        if img is None:
            raw_missing_images += 1
            continue
        if label_id is None or label_id not in range(len(label_names)):
            raw_missing_labels += 1
            continue

        try:
            img.verify()
            # Po verify() obiekt PIL wymaga ponownego odczytu danych z oryginału
            img = split_data[idx]["image"]
        except Exception:
            corrupted_images += 1
            continue

        class_name = label_names[label_id]
        sample_id = f"{split_name}_{idx:04d}"
        ids.append(sample_id)

        # Zapis 2 przykładowych obrazów na klasę ze zbioru train do data/sample/
        if split_name == "train" and sample_counts[class_name] < 2:
            sample_path = f"data/sample/{class_name}_{sample_counts[class_name] + 1}.jpg"
            img.save(sample_path, format="JPEG", quality=95)
            sample_counts[class_name] += 1

        img_rgb = img.convert("RGB")
        w, h = img_rgb.size
        img_bytes = img_rgb.tobytes()

        md5_hash = hashlib.md5(img_bytes).hexdigest()
        phash_val = imagehash.phash(img_rgb)

        records.append({
            "sample_id": sample_id,
            "split": split_name,
            "label_id": label_id,
            "class_name": class_name,
            "width": w,
            "height": h,
            "channels": len(img_rgb.getbands()),
            "md5": md5_hash,
            "phash": phash_val
        })

    out_name = "final_test_ids.txt" if split_name == "test" else f"{split_name}_ids.txt"
    with open(f"splits/{out_name}", "w", encoding="utf-8") as f:
        f.write("\n".join(ids) + "\n")
    print(f"Zapisano {len(ids)} identyfikatorów do splits/{out_name}")

df = pd.DataFrame(records)

print("\n==========================================")
print("WYNIKI AUDYTU DANYCH ŹRÓDŁOWYCH:")
print("==========================================")

print("\n1. Weryfikacja surowych danych źródłowych (przed przetwarzaniem):")
print(f"Brakujące obiekty obrazów (image is None): {raw_missing_images}")
print(f"Brakujące lub błędne etykiety (labels):    {raw_missing_labels}")
print(f"Uszkodzone pliki obrazów (PIL verify):     {corrupted_images}")

print("\n2. Rozkład klas:")
print(pd.crosstab(df["split"], df["class_name"], margins=True))

print("\n3. Wymiary obrazów:")
print(f"Szerokość: {df['width'].unique()}, Wysokość: {df['height'].unique()}, Kanały: {df['channels'].unique()}")

exact_dups = df[df.duplicated(subset=["md5"], keep=False)]
print(f"\n4. Dokładne duplikaty (MD5): {len(exact_dups)}")

print("\n5. Sprawdzanie podobieństwa między podziałami (pHash <= 2)...")
train_df = df[df["split"] == "train"]
other_df = df[df["split"] != "train"]

near_dups = 0
for _, row_o in other_df.iterrows():
    for _, row_t in train_df.iterrows():
        if (row_o["phash"] - row_t["phash"]) <= 2:
            near_dups += 1

print(f"Liczba podejrzanych par między podziałami: {near_dups}")
print(f"Zapisano przykładowe obrazy w katalogu data/sample/: {sorted(os.listdir('data/sample'))}")