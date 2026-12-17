import glob
import json
import os
import re
import sys
from collections import defaultdict

TEXT_DIR = sys.argv[1] if len(sys.argv) > 1 else "data/text"
OUT_JSON = sys.argv[2] if len(sys.argv) > 2 else "data/transactions.json"
os.makedirs(os.path.dirname(OUT_JSON) or ".", exist_ok=True)


def parse_tr_float(s):
    return float(s.strip().replace(".", "").replace(",", "."))


SKIP_PATTERNS = [
    r"HESAPTAN\s*AKTARIM",
    r"KARTTAN\s*AKTARIM",
    r"OTOMAT[İI]K\s*[ÖO]DEME",
    r"OTOMAT[İI]K\s*TAHS[İI]LAT",
    r"MAX[İI]PUAN\s*[İI]LAVE",
    r"MAX[İI]PUAN\s*D[ÜU]ZELTME",
    r"[İI]PTAL\s*ED[İI]LEN\s*MAX[İI]M[İI]L",
    r"B[İI]R\s*[ÖO]NCEK[İI]\s*HESAP\s*[ÖO]ZET[İI]",
    r"FA[İI]Z[İI]?\s*TUTARI",
    r"NAK[İI]T\s*AVANS\s*[ÜU]CRET",
    r"KKDF",
    r"BSMV",
    r"DEV[İI]R\s*BAK[İI]YE",
    r"BLACK\s*RESTORAN\s*INDIRIM",
    r"BLACK\s*YURTDISIHARC\s*IND",
    r"BLACK\s*OTOPARK\s*INDIRIM",
    r"BLACK\s*AMAZON\s*PRIME\s*INDIRIM",
    r"MAX[İI]PUAN\s*HARCAMA",
    r"KRED[İI]\s*KARTI\s*YILLIK\s*[ÜU]CRET",
    r"[İI]ADE/",
    r"HESAP\s*KES[İI]M\s*TAR[İI]H[İI]",
    r"HESAP\s*[ÖO]ZET[İI]\s*BORCU",
]
SKIP_RE = re.compile("|".join(SKIP_PATTERNS), re.IGNORECASE)

CATEGORIES = [
    ("Market & Gıda", [r"MİGROS", r"MIGROS", r"CARREFOUR", r"A101", r"BİM", r"BIM ", r"ŞOK", r"SOK ", r"MACRO", r"GETİR", r"GETIR", r"FİLE", r"FILE ", r"MANAV", r"FIRIN", r"KASAP", r"PEYNİR", r"PEYNIR", r"DIVLE", r"EKMEK", r"PASTA", r"KURU YEMİŞ", r"KURUYEMIS", r"GIDA", r"MARKET", r"TEKEL", r"SAATLI FIRIN", r"METRO"]),
    ("Restoran & Kafe", [r"RESTORAN", r"RESTAURAN", r"CAFE", r"KAFE", r"COFFEE", r"STARBUCKS", r"ESPRESSOLAB", r"KAHVE", r"BÜFE", r"BUFE", r"KEBAP", r"PIZZA", r"BURGER", r"DÖNER", r"DONER", r"YEMEKSEPET", r"UBER EATS", r"UMUS", r"LOKANTA", r"BISTRO", r"BALIK", r"MEYHANE", r"PUB", r"LAHMACUN", r"KÖFTECİ", r"KOFTECI", r"BELTUR", r"TOWNHOUSE", r"PELIT", r"PELİT", r"MENEMENCİ", r"PIDE", r"PİDE", r"KAFETERYA", r"SUADIYE"]),
    ("Akaryakıt & Ulaşım", [r"PETROL", r"OPET", r"SHELL", r"BP ", r"TOTAL", r"AYTEMİZ", r"PO ", r"İSPARK", r"ISPARK", r"OTOPARK", r"UBER", r"BITAKSI", r"MARTI", r"THY", r"TURKISH AIR", r"PEGASUS", r"AJET", r"HGS", r"OGS", r"KÖPRÜ", r"OTOYOL", r"İDO", r"IDO", r"TCDD", r"VALE", r"BILETBANK", r"SABIHA GOKCEN", r"TURIZM"]),
    ("Fatura & Abonelik", [r"FAT\.ÖDE", r"FATURA ÖDEME", r"ENERJISA", r"İGDAŞ", r"IGDAS", r"İSKİ", r"ISKI", r"ISTANBUL SU", r"TURKSAT", r"TT MOBIL", r"TTNET", r"TURKCELL", r"VODAFONE", r"TURK TELEKOM", r"GOOGLE\*WORKSPACE", r"GOOGLE WORKSPACE", r"APPLE\.COM", r"NETFLIX", r"SPOTIFY", r"YOUTUBE", r"OPENAI", r"CHATGPT", r"ANTHROPIC", r"CLAUDE", r"DALNET"]),
    ("Sağlık & Eczane", [r"ECZANE", r"ECZ\.", r"SAGLIK", r"SAĞLIK", r"HASTANE", r"KLİNİK", r"KLINIK", r"DOKTOR", r"DİŞ", r"OPTİK", r"OPTIK", r"MEDİKAL", r"MEDIKAL", r"KASDAŞ KADIKÖY"]),
    ("E-Ticaret & Alışveriş", [r"TRENDYOL", r"AMAZON", r"HEPSİBURADA", r"HEPSIBURADA", r"N11", r"ÇİÇEKSEPETİ", r"IKEA", r"EBEBEK", r"MARKS & SPENCER", r"ZARA", r"MANGO", r"LC WAIKIKI", r"DECATHLON", r"TEKNOSA", r"MEDİA MARKT", r"MEDIAMARKT", r"VATAN", r"KOÇTAŞ", r"KOCTAS", r"BAUHAUS", r"SUPERSTE", r"PERAKENDE", r"MAĞAZA", r"MAGAZA", r"DÜKKAN", r"DUKKAN", r"APPLE ONLINE", r"H&M", r"SPOR MALZEMELER", r"OYUNCAK", r"GÜMRÜKSÜZ", r"TEMU"]),
    ("Eğitim & Kurum", [r"UNIVERSITE", r"ÜNİVERSİTE", r"OKUL", r"OKU\b", r"MONTESSORI", r"KİTAP", r"KITAP", r"D&R", r"IDEFIX", r"KIRTASIYE", r"AYDINLANMA"]),
]


def categorize(desc):
    u = desc.upper()
    for cat, pats in CATEGORIES:
        for p in pats:
            if re.search(p, u):
                return cat
    return "Diğer"


seen_stmts = set()
txns = []

AMT_RE = re.compile(r"(-?\d{1,3}(?:\.\d{3})*,\d{2})")
CHUNK_RE = re.compile(r"(?=\b\d{2}/\d{2}/\d{4}\s)")

year_dirs = sorted(d for d in os.listdir(TEXT_DIR) if os.path.isdir(os.path.join(TEXT_DIR, d))) if os.path.isdir(TEXT_DIR) else []
for year in year_dirs:
    for path in sorted(glob.glob(os.path.join(TEXT_DIR, year, "*.txt"))):
        fname = os.path.basename(path)
        if "Hesap O" not in fname and "Hesap Ö" not in fname:
            continue
        if " - EUR - " in fname or " - USD - " in fname:
            continue

        txt = open(path, encoding="utf-8", errors="ignore").read()
        # Also detect EUR/USD statements from body text (pre-Dec 2025 EUR statements lack " - EUR - " in filename)
        header_sample = txt[:2500]
        if re.search(r"Hesap\s*Özeti\s*Borcu:\s*[\d.,]+\s*(EURO|EUR|USD)", header_sample, re.IGNORECASE) or "EURO Hesap Özetiniz" in header_sample:
            continue

        m_fn = re.search(r"(\d{4})[xX*]{4,8}(\d{4})", fname)
        card = m_fn.group(2) if m_fn else "Unknown"
        m_date = re.search(r"Hesap Kesim Tarihi:\s*(\d{2}\.\d{2}\.\d{4})", txt)
        kesim = m_date.group(1) if m_date else fname
        stmt_key = (kesim, card)
        if stmt_key in seen_stmts:
            continue
        seen_stmts.add(stmt_key)

        lines = []
        for ln in txt.splitlines():
            s = ln.strip()
            if s.startswith("--- PAGE") or s.startswith("Müşteri Limiti:") or s.startswith("Kullanılabilir") or s.startswith("Toplam Kart") or s.startswith("Toplam Kullanılabilir"):
                continue
            lines.append(s)
        flat = " ".join(lines)

        for chunk in CHUNK_RE.split(flat):
            m = re.match(r"^(\d{2}/\d{2}/\d{4})\s+(.+)$", chunk.strip())
            if not m:
                continue
            tdate, rest = m.group(1), m.group(2)
            for stop in ["Müşteri Limiti:", "SANAL KART NO:", "SANALKART NO:", "Önemli Bilgi", "Sayın Müşterimiz", "İş Bankası A.Ş.", "*** ÖDEMELERINIZ", "AYLIK TAKSİTLİ BORÇ TOPLAMI", "KALAN TAKSİTLİ BORÇ TOPLAMI", "Bir önceki dönem"]:
                if stop in rest:
                    rest = rest.split(stop)[0]
            if SKIP_RE.search(rest):
                continue

            cleaned = re.sub(r"KAZANILAN\s*MAX[İI]M[İI]L:\s*[\d.,]*", "", rest, flags=re.IGNORECASE)
            cleaned = re.sub(r"MAX[İI]PUAN:\s*[\d.,]*", "", cleaned, flags=re.IGNORECASE)
            cleaned = re.sub(r"\d+/\d+\s+taksidi\s*\([\d.,]+\)", "", cleaned)
            amts = AMT_RE.findall(cleaned)
            if not amts:
                continue
            amt = parse_tr_float(amts[0])
            if amt <= 0 or amt > 500000:
                continue

            pos = cleaned.find(amts[0])
            desc = re.sub(r"\s+", " ", cleaned[:pos]).strip()
            # Skip refunds/discounts where trailing '-' is attached to description right before amount
            if desc.endswith("-"):
                continue
            desc = re.sub(r"\s+KAZANILAN$", "", desc).strip()
            merchant = re.sub(r"\s*(ISTANBUL|İSTANBUL|ANKARA|IZMIR|KIRKLARELİ|KASTAMONU|YALOVA)\s*(TR|TU)?$", "", desc, flags=re.IGNORECASE).strip()
            if not merchant:
                continue

            dd, mm, yyyy = tdate.split("/")
            if not ("2013" <= yyyy <= "2026"):
                continue

            txns.append({
                "date": tdate,
                "ym": f"{yyyy}-{mm}",
                "year": yyyy,
                "card": card,
                "merchant": merchant,
                "raw_desc": desc,
                "category": categorize(desc),
                "amount": amt,
            })

print(f"Parsed {len(txns)} TL purchase transactions across {len(seen_stmts)} statements.")

TUFE_MONTHLY = {
    "2024-01": 6.70, "2024-02": 4.53, "2024-03": 3.16, "2024-04": 3.18,
    "2024-05": 3.37, "2024-06": 1.64, "2024-07": 3.23, "2024-08": 2.47,
    "2024-09": 2.97, "2024-10": 2.88, "2024-11": 2.24, "2024-12": 1.03,
    "2025-01": 5.03, "2025-02": 2.27, "2025-03": 2.46, "2025-04": 3.00,
    "2025-05": 1.53, "2025-06": 1.37, "2025-07": 2.06, "2025-08": 2.04,
    "2025-09": 3.23, "2025-10": 2.55, "2025-11": 0.87, "2025-12": 0.89,
    "2026-01": 4.84, "2026-02": 2.96, "2026-03": 1.94, "2026-04": 4.18,
    "2026-05": 1.71, "2026-06": 0.99, "2026-07": 1.78, "2026-08": 1.84,
    "2026-09": 1.84, "2026-10": 2.58, "2026-11": 1.11,
}

UFE_MONTHLY = {
    "2024-01": 4.14, "2024-02": 3.74, "2024-03": 3.29, "2024-04": 3.60,
    "2024-05": 1.96, "2024-06": 1.38, "2024-07": 1.94, "2024-08": 1.68,
    "2024-09": 1.37, "2024-10": 1.29, "2024-11": 0.66, "2024-12": 0.40,
    "2025-01": 3.06, "2025-02": 2.12, "2025-03": 1.88, "2025-04": 2.76,
    "2025-05": 2.48, "2025-06": 2.46, "2025-07": 1.73, "2025-08": 2.48,
    "2025-09": 2.52, "2025-10": 1.63, "2025-11": 0.84, "2025-12": 0.75,
    "2026-01": 2.67, "2026-02": 2.43, "2026-03": 2.30, "2026-04": 3.17,
    "2026-05": 2.75, "2026-06": 1.80, "2026-07": 1.52, "2026-08": 2.57,
    "2026-09": 2.07, "2026-10": 1.65, "2026-11": 1.31,
}


TUFE_ANNUAL_HIST = {
    2013: 7.40, 2014: 8.17, 2015: 8.81, 2016: 8.53, 2017: 11.92,
    2018: 20.30, 2019: 11.84, 2020: 14.60, 2021: 36.08, 2022: 64.27, 2023: 64.77,
}
UFE_ANNUAL_HIST = {
    2013: 6.97, 2014: 6.36, 2015: 5.71, 2016: 9.94, 2017: 15.47,
    2018: 33.64, 2019: 7.36, 2020: 25.15, 2021: 79.89, 2022: 97.72, 2023: 44.22,
}

for y, r in TUFE_ANNUAL_HIST.items():
    m_rate = ((1.0 + r / 100.0) ** (1.0 / 12.0) - 1.0) * 100.0
    for m in range(1, 13):
        TUFE_MONTHLY[f"{y}-{m:02d}"] = m_rate

for y, r in UFE_ANNUAL_HIST.items():
    m_rate = ((1.0 + r / 100.0) ** (1.0 / 12.0) - 1.0) * 100.0
    for m in range(1, 13):
        UFE_MONTHLY[f"{y}-{m:02d}"] = m_rate


def build_factors(monthly_map):
    idx = {}
    val = 1.0
    for ym in sorted(monthly_map.keys()):
        val *= (1.0 + monthly_map[ym] / 100.0)
        idx[ym] = val
    base_val = idx["2026-11"]
    factors = {ym: base_val / v for ym, v in idx.items()}
    factors["2026-12"] = 1.0
    return factors


tufe_factors = build_factors(TUFE_MONTHLY)
ufe_factors = build_factors(UFE_MONTHLY)

by_year = defaultdict(float)
by_year_tufe = defaultdict(float)
by_year_ufe = defaultdict(float)
by_year_cnt = defaultdict(int)
by_cat_year = defaultdict(float)
by_merch = defaultdict(lambda: [0, 0.0])

for t in txns:
    ft = tufe_factors.get(t["ym"], 1.0)
    fu = ufe_factors.get(t["ym"], 1.0)
    t["amount_tufe"] = round(t["amount"] * ft, 2)
    t["amount_ufe"] = round(t["amount"] * fu, 2)
    by_year[t["year"]] += t["amount"]
    by_year_tufe[t["year"]] += t["amount_tufe"]
    by_year_ufe[t["year"]] += t["amount_ufe"]
    by_year_cnt[t["year"]] += 1
    by_cat_year[(t["year"], t["category"])] += t["amount"]
    by_merch[t["merchant"]][0] += 1
    by_merch[t["merchant"]][1] += t["amount"]

for y in sorted(by_year.keys()):
    print(f"Year {y}: Nominal={by_year[y]:,.2f} TL | TUFE Reel={by_year_tufe[y]:,.2f} TL | UFE(TEFE) Reel={by_year_ufe[y]:,.2f} TL ({by_year_cnt[y]} txns)")

print("\n=== TOP 15 MERCHANTS (NOMINAL) ===")
for m, (cnt, tot) in sorted(by_merch.items(), key=lambda x: -x[1][1])[:15]:
    print(f"{m[:35]:35s} | {cnt:3d}x | {tot:10,.2f} TL")

txns.sort(key=lambda x: (x["ym"], x["date"]))
out_json = OUT_JSON
with open(out_json, "w", encoding="utf-8") as f:
    json.dump(txns, f, ensure_ascii=False, indent=2)
print(f"\nSaved {out_json}")
