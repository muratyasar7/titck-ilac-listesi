"""TİTCK'nin kamuya açık ilaç listelerinden barkod → ürün adı listesi (names.json) üretir.

Kaynak: Ruhsatlı Beşeri Tıbbi Ürünler Listesi (her cuma) ve SKRS E-Reçete İlaç Listesi (her salı), titck.gov.tr.
Ruhsatlı listedeki ad önce gelir (ambalajı da yazıyor: "…, 100 TABLET"). Anahtar 14 haneye tamamlanmış GTIN;
kontrol hanesi tutmayan kodlar alınmaz. Çalıştır: python build.py
"""
import io, json, re, sys, time, urllib.request
import openpyxl

PAGES = [  # (sayfa, [(sayfa no, ilk veri satırı, barkod sütunu, ad sütunu)])
    ("https://www.titck.gov.tr/dinamikmodul/85", [(0, 2, 1, 2), (1, 2, 1, 2)]),  # ruhsatlı, geçici izinli alerjenler
    ("https://www.titck.gov.tr/dinamikmodul/43", [(0, 3, 1, 0), (1, 3, 1, 0)]),  # e-reçete aktif, pasif
]


def get(url):
    for i in range(5):  # TİTCK art arda isteklerde bağlantıyı kesebiliyor
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            return urllib.request.urlopen(req, timeout=180).read()
        except OSError:
            if i == 4: raise
            time.sleep(5 * (i + 1))


def latest_xlsx(page_html):
    found = []
    for row in re.findall(r"<tr\b.*?</tr>", page_html, re.S | re.I):
        link, day = re.search(r'href="([^"]+\.xlsx)"', row, re.I), re.search(r"\b(\d\d)/(\d\d)/(\d{4})\b", row)
        if link and day:
            found.append((day.group(3) + day.group(2) + day.group(1), link.group(1).replace(" ", "%20")))
    if not found: sys.exit("TİTCK sayfasında XLSX bağlantısı yok; sayfa yapısı değişmiş olabilir.")
    return max(found)


def gtin_ok(k):
    d = [int(c) for c in k]
    return (10 - sum(x * (3 if i % 2 == 0 else 1) for i, x in enumerate(d[:-1])) % 10) % 10 == d[-1]


names, sources = {}, []
for page, sheets in PAGES:
    day, url = latest_xlsx(get(page).decode("utf-8", "replace"))
    print(f"{day}  {url}")
    sources.append(day)
    wb = openpyxl.load_workbook(io.BytesIO(get(url)), read_only=True)
    for sheet, first, bc, nm in sheets:
        for r in wb.worksheets[sheet].iter_rows(min_row=first + 1, values_only=True):
            code, name = str(r[bc] or "").strip(), " ".join(str(r[nm] or "").split())
            if not code.isdigit() or len(code) > 14 or not name: continue
            key = code.zfill(14)
            if key not in names and gtin_ok(key):
                names[key] = name

# Bozuk/yarım indirme yayımlanmasın: liste birden çok küçülmüşse dur.
if len(names) < 20000: sys.exit(f"Yalnız {len(names)} ürün; TİTCK dosyası eksik olabilir, yayımlanmadı.")

with open("names.json", "w", encoding="utf-8", newline="\n") as f:
    f.write("{\n" + ",\n".join(f"{json.dumps(k)}:{json.dumps(v, ensure_ascii=False)}" for k, v in sorted(names.items())) + "\n}\n")
# Telefon önce bunu okuyor (birkaç bayt); değişmediyse names.json indirilmiyor.
with open("version.txt", "w", encoding="utf-8", newline="\n") as f:
    f.write("-".join(sources) + "\n")
print(len(names), "ürün")
