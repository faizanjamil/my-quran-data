import json
import os
import urllib.parse
import urllib.request

# 1. ضروری فولڈرز بنائیں
for folder in ["arabic", "translations", "audio", "meta", "fonts"]:
  os.makedirs(folder, exist_ok=True)


def fetch_api(host, path):
  url = urllib.parse.urlunparse(("https", host, path, "", "", ""))
  print("Downloading:", url)
  req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
  with urllib.request.urlopen(req, timeout=30) as response:
    return json.loads(response.read().decode("utf-8"))


# 2. AlQuran.cloud سے عربی، اردو تراجم اور آڈیو ڈاؤن لوڈ کریں
editions = {
    "arabic/quran-uthmani.json": "quran-uthmani",
    "arabic/quran-simple.json": "quran-simple",
    "translations/ur-kanzuliman.json": "ur.kanzuliman",
    "translations/ur-qadri.json": "ur.qadri",
    "audio/ar-alafasy.json": "ar.alafasy",
}

for file_path, edition_id in editions.items():
  try:
    raw_data = fetch_api("api.alquran.cloud", f"/v1/quran/{edition_id}")
    with open(file_path, "w", encoding="utf-8") as f:
      json.dump(raw_data["data"]["surahs"], f, ensure_ascii=False, indent=2)
    print(f"Saved: {file_path}")
  except Exception as e:
    print(f"Error downloading {edition_id}: {e}")

# 3. Quran.com API سے Indopak Nastaleeq رسم الخط ڈاؤن لوڈ کریں
try:
  indo_raw = fetch_api(
      "https://quran.com", "/api/v4/quran/verses/indopak_nastaleeq"
  )
  surahs_dict = {}
  for verse in indo_raw["verses"]:
    surah_num, ayah_num = map(int, verse["verse_key"].split(":"))
    if surah_num not in surahs_dict:
      surahs_dict[surah_num] = {"number": surah_num, "ayahs": []}
    surahs_dict[surah_num]["ayahs"].append({
        "numberInSurah": ayah_num,
        "verse_key": verse["verse_key"],
        "text": verse.get(
            "text_indopak_nastaleeq", verse.get("text_indopak", "")
        ),
    })
  with open("arabic/quran-indopak-nastaleeq.json", "w", encoding="utf-8") as f:
    json.dump(list(surahs_dict.values()), f, ensure_ascii=False, indent=2)
  print("Saved: arabic/quran-indopak-nastaleeq.json")
except Exception as e:
  print(f"Error downloading Indopak: {e}")

# 4. قرآن کا میٹا ڈیٹا ڈاؤن لوڈ کریں
try:
  meta_raw = fetch_api("api.alquran.cloud", "/v1/meta")
  with open("meta/quran-meta.json", "w", encoding="utf-8") as f:
    json.dump(meta_raw["data"], f, ensure_ascii=False, indent=2)
  print("Saved: meta/quran-meta.json")
except Exception as e:
  print(f"Error downloading Meta: {e}")

# 5. ماسٹر index.json فائل بنائیں
index_content = {
    "version": "1.1",
    "meta": "meta/quran-meta.json",
    "fonts": {
        "indopak-nastaleeq": {
            "family": "IndopakNastaleeq",
            "ttf": "fonts/indopak-nastaleeq.ttf",
            "woff2": "fonts/indopak-nastaleeq.woff2",
        }
    },
    "arabic": [
        {
            "id": "indopak-nastaleeq",
            "name": "انڈو پاک نستعلیق",
            "font": "IndopakNastaleeq",
            "file": "arabic/quran-indopak-nastaleeq.json",
        },
        {
            "id": "quran-uthmani",
            "name": "رسم عثمانی",
            "file": "arabic/quran-uthmani.json",
        },
        {
            "id": "quran-simple",
            "name": "عربی سادہ متن",
            "file": "arabic/quran-simple.json",
        },
    ],
    "translations": [
        {
            "id": "ur-kanzuliman",
            "name": "کنزالایمان",
            "lang": "ur",
            "file": "translations/ur-kanzuliman.json",
        },
        {
            "id": "ur-qadri",
            "name": "عرفان القرآن",
            "lang": "ur",
            "file": "translations/ur-qadri.json",
        },
    ],
    "audio": [{
        "id": "ar-alafasy",
        "name": "مشارى راشد العفاسی",
        "file": "audio/ar-alafasy.json",
    }],
}

with open("index.json", "w", encoding="utf-8") as f:
  json.dump(index_content, f, ensure_ascii=False, indent=2)

print("مکمل! تمام فائلز اور index.json کامیابی سے تیار ہو گئی ہیں۔")
