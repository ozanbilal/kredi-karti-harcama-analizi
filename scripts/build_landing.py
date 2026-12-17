import base64
import json
import os
import sys

TX_PATH = sys.argv[1] if len(sys.argv) > 1 else "data/transactions.json"
HTML_PATH = sys.argv[2] if len(sys.argv) > 2 else "dist/index.html"
LOGO_PATH = sys.argv[3] if len(sys.argv) > 3 else ""
os.makedirs(os.path.dirname(HTML_PATH) or ".", exist_ok=True)

with open(TX_PATH, encoding="utf-8") as f:
    txns = json.load(f)

tx_json = json.dumps(txns, ensure_ascii=False)

if LOGO_PATH and os.path.exists(LOGO_PATH):
    b64 = base64.b64encode(open(LOGO_PATH, "rb").read()).decode()
    logo_html = f'<img src="data:image/png;base64,{b64}" alt="GEOPROJE" style="height:34px;width:auto;display:block" />'
else:
    logo_html = """<svg viewBox="0 0 220 38" style="height:32px;width:auto;display:block" aria-label="GEOPROJE">
      <text x="0" y="28" font-family="IBM Plex Sans, sans-serif" font-weight="700" font-size="26" letter-spacing="1" fill="#17170f">GEO</text>
      <polygon points="62,7 84,7 73,29" fill="#ffed00" stroke="#17170f" stroke-width="1.2"/>
      <text x="90" y="28" font-family="IBM Plex Sans, sans-serif" font-weight="700" font-size="26" letter-spacing="1" fill="#17170f">PROJE</text>
    </svg>"""

html = f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>GEOPROJE · 10 Yıllık Harcama Analizi (2017–2026)</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<style>
  :root {{
    --gp-ink: #17170f;
    --gp-navy: #1a2332;
    --gp-accent: #f5c518;
    --gp-muted: #5b6472;
    --gp-line: #c9d0d8;
    --gp-band: #f2f4f7;
    --gp-white: #ffffff;
    --mono: "IBM Plex Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
    --sans: "IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  }}
  * {{ box-sizing: border-box; border-radius: 0 !important; box-shadow: none !important; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    margin: 0;
    font-family: var(--sans);
    background: var(--gp-white);
    color: var(--gp-ink);
    line-height: 1.55;
    -webkit-font-smoothing: antialiased;
  }}

  /* Topbar (White + Hairline + Yellow Progress) */
  .topbar {{
    position: sticky; top: 0; z-index: 60;
    background: var(--gp-white);
    border-bottom: 1px solid var(--gp-line);
  }}
  .scroll-bar {{
    position: absolute; bottom: -1px; left: 0; height: 3px; width: 0%;
    background: var(--gp-accent);
  }}
  .topbar-inner {{
    max-width: 1320px; margin: 0 auto; padding: 12px 24px;
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px;
  }}
  .doc-id {{
    font-family: var(--mono); font-size: 11px; color: var(--gp-muted); letter-spacing: 0.04em;
  }}
  .active-chips {{ display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }}
  .chip {{
    display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px;
    font-family: var(--mono); font-size: 11px; font-weight: 600;
    background: var(--gp-band); border: 1px solid var(--gp-line); color: var(--gp-ink); cursor: pointer;
  }}
  .chip.accent {{ background: var(--gp-accent); border-color: var(--gp-ink); color: var(--gp-ink); }}
  .mode-switch {{
    display: inline-flex; border: 1px solid var(--gp-line); background: var(--gp-white);
  }}
  .mode-btn {{
    border: none; border-right: 1px solid var(--gp-line); background: var(--gp-white); color: var(--gp-muted);
    padding: 7px 14px; font-family: var(--mono); font-size: 11.5px; font-weight: 600; cursor: pointer;
  }}
  .mode-btn:last-child {{ border-right: none; }}
  .mode-btn.active {{
    background: var(--gp-navy); color: var(--gp-white);
    border-bottom: 3px solid var(--gp-accent);
    padding-bottom: 4px;
  }}

  /* Cover / Hero (White Ground, Sharp Geometry, Navy Ribbon + Yellow Rule) */
  .hero-wrap {{ max-width: 1320px; margin: 0 auto; padding: 28px 24px 0; }}
  .hero {{
    border: 1px solid var(--gp-line);
    background: var(--gp-white);
    display: grid; grid-template-columns: 1fr 1.25fr; min-height: 500px;
  }}
  @media (max-width: 980px) {{
    .hero {{ grid-template-columns: 1fr; min-height: auto; }}
    #three-stage {{ min-height: 360px; border-left: none !important; border-top: 1px solid var(--gp-line); }}
  }}
  .hero-copy {{
    padding: 40px 36px;
    display: flex; flex-direction: column; justify-content: center;
    background: var(--gp-white);
  }}
  .yellow-bar {{ width: 72px; height: 8px; background: var(--gp-accent); margin-bottom: 18px; }}
  .kicker {{
    font-family: var(--mono); font-size: 11px; font-weight: 600; letter-spacing: 0.08em;
    text-transform: uppercase; color: var(--gp-muted); margin-bottom: 10px;
  }}
  .hero h1 {{
    margin: 0 0 16px; font-size: clamp(28px, 3.2vw, 42px); font-weight: 700;
    line-height: 1.12; letter-spacing: -0.025em; color: var(--gp-navy);
  }}
  .hero-lead {{
    margin: 0 0 26px; color: var(--gp-muted); font-size: 14.5px; max-width: 480px;
  }}
  .hero-strip {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 0;
    border: 1px solid var(--gp-line); background: var(--gp-band); margin-bottom: 24px;
  }}
  .h-kpi {{ padding: 13px 14px; border-right: 1px solid var(--gp-line); }}
  .h-kpi:last-child {{ border-right: none; }}
  .h-kpi .l {{ font-family: var(--mono); font-size: 10px; color: var(--gp-muted); text-transform: uppercase; letter-spacing: 0.05em; }}
  .h-kpi .v {{ font-family: var(--mono); font-size: 17.5px; font-weight: 700; color: var(--gp-ink); margin-top: 4px; font-variant-numeric: tabular-nums; }}
  .h-kpi .s {{ font-size: 11px; color: var(--gp-muted); margin-top: 2px; }}
  .hero-cta {{
    display: inline-flex; align-items: center; gap: 10px; width: fit-content;
    padding: 11px 20px; font-family: var(--mono); font-size: 12px; font-weight: 700;
    background: var(--gp-navy); color: var(--gp-white); text-decoration: none;
    border-bottom: 4px solid var(--gp-accent);
  }}
  .hero-cta:hover {{ background: var(--gp-ink); }}
  .cover-ribbon {{
    height: 10px; background: var(--gp-navy); border-bottom: 4px solid var(--gp-accent);
  }}

  /* Three.js Architectural Light Stage */
  #three-stage {{
    position: relative; width: 100%; height: 100%; min-height: 460px; cursor: grab;
    background: var(--gp-band) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='44' height='44'%3E%3Cpath d='M44 0H0v44' fill='none' stroke='%23c9d0d8' stroke-width='0.8' opacity='0.5'/%3E%3C/svg%3E");
    border-left: 1px solid var(--gp-line);
  }}
  #three-stage:active {{ cursor: grabbing; }}
  .cam-presets {{
    position: absolute; top: 14px; right: 14px; z-index: 5;
    display: flex; border: 1px solid var(--gp-line); background: var(--gp-white);
  }}
  .cam-btn {{
    border: none; border-right: 1px solid var(--gp-line); background: var(--gp-white); color: var(--gp-muted);
    padding: 5px 10px; font-family: var(--mono); font-size: 10.5px; font-weight: 600; cursor: pointer;
  }}
  .cam-btn:last-child {{ border-right: none; }}
  .cam-btn.active, .cam-btn:hover {{ background: var(--gp-navy); color: var(--gp-white); }}
  .three-hud {{
    position: absolute; bottom: 12px; right: 14px; z-index: 5;
    background: var(--gp-white); border: 1px solid var(--gp-line);
    padding: 5px 10px; font-family: var(--mono); font-size: 10.5px; color: var(--gp-muted); pointer-events: none;
  }}
  .three-tooltip {{
    position: absolute; z-index: 6; pointer-events: none; opacity: 0;
    transform: translate(-50%, -115%);
    background: var(--gp-navy); border-bottom: 3px solid var(--gp-accent);
    padding: 9px 13px; color: var(--gp-white); min-width: 195px;
  }}
  .three-tooltip .tt-yr {{ font-family: var(--mono); font-size: 11px; color: var(--gp-accent); font-weight: 700; }}
  .three-tooltip .tt-val {{ font-family: var(--mono); font-size: 14.5px; font-weight: 700; margin: 2px 0; }}
  .three-tooltip .tt-sub {{ font-size: 11px; color: #d1d5db; }}

  /* Main Container */
  .container {{ max-width: 1320px; margin: 0 auto 70px; padding: 0 24px; }}
  .sec-head {{
    margin: 44px 0 16px; padding-top: 16px; border-top: 1px solid var(--gp-line);
    display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 12px;
  }}
  .sec-kicker {{ font-family: var(--mono); font-size: 10.5px; font-weight: 700; letter-spacing: 0.09em; color: var(--gp-muted); text-transform: uppercase; }}
  .sec-head h2 {{ margin: 4px 0 0; font-size: 22px; font-weight: 700; color: var(--gp-navy); letter-spacing: -0.015em; }}
  .sec-head p {{ margin: 4px 0 0; font-size: 13.5px; color: var(--gp-muted); }}

  /* 4-Chapter Editorial Rail */
  .chapters {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }}
  @media (max-width: 1020px) {{ .chapters {{ grid-template-columns: repeat(2, 1fr); }} }}
  @media (max-width: 600px) {{ .chapters {{ grid-template-columns: 1fr; }} }}
  .chap {{
    background: var(--gp-white); border: 1px solid var(--gp-line); border-top: 4px solid var(--gp-navy);
    padding: 18px 20px; cursor: pointer;
  }}
  .chap:hover, .chap.active {{ background: var(--gp-band); border-top-color: var(--gp-accent); }}
  .chap-k {{ font-family: var(--mono); font-size: 10px; font-weight: 700; letter-spacing: 0.06em; color: var(--gp-muted); text-transform: uppercase; }}
  .chap h3 {{ margin: 7px 0 6px; font-size: 15.5px; font-weight: 700; color: var(--gp-navy); }}
  .chap p {{ margin: 0; font-size: 13px; color: var(--gp-muted); }}

  /* Panels & Segmented Controls */
  .card {{
    background: var(--gp-white); border: 1px solid var(--gp-line);
    padding: 22px 24px; margin-bottom: 20px;
  }}
  .card-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 14px; }}
  .card-title {{ font-size: 16px; font-weight: 700; color: var(--gp-navy); }}
  .seg {{ display: inline-flex; border: 1px solid var(--gp-line); background: var(--gp-band); }}
  .seg button {{
    border: none; border-right: 1px solid var(--gp-line); background: transparent; color: var(--gp-muted);
    padding: 5px 11px; font-family: var(--mono); font-size: 11px; font-weight: 600; cursor: pointer;
  }}
  .seg button:last-child {{ border-right: none; }}
  .seg button.active {{ background: var(--gp-navy); color: var(--gp-white); }}

  .svg-box {{ position: relative; width: 100%; }}
  svg.viz {{ width: 100%; height: auto; display: block; overflow: visible; }}
  .viz-tooltip {{
    position: absolute; z-index: 15; pointer-events: none; opacity: 0;
    transform: translateX(-50%);
    background: var(--gp-navy); color: var(--gp-white); border-bottom: 3px solid var(--gp-accent);
    padding: 9px 12px; font-size: 12px; min-width: 190px;
  }}
  .grid-2 {{ display: grid; grid-template-columns: 1.15fr 1fr; gap: 18px; }}
  @media (max-width: 960px) {{ .grid-2 {{ grid-template-columns: 1fr; }} }}

  .legend-row {{ display: flex; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--gp-muted); margin-top: 10px; }}
  .leg-item {{ display: inline-flex; align-items: center; gap: 6px; cursor: pointer; }}
  .leg-swatch {{ width: 12px; height: 12px; border: 1px solid var(--gp-ink); }}

  /* Merchant Showcase */
  .merch-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(245px, 1fr)); gap: 12px; }}
  .merch-card {{
    background: var(--gp-white); border: 1px solid var(--gp-line);
    padding: 15px 17px; display: flex; flex-direction: column; justify-content: space-between;
  }}
  .merch-rank {{ font-family: var(--mono); font-size: 10.5px; font-weight: 700; color: var(--gp-muted); text-transform: uppercase; }}
  .merch-name {{ font-size: 14px; font-weight: 700; margin: 4px 0 8px; color: var(--gp-navy); word-break: break-word; }}
  .merch-foot {{ display: flex; justify-content: space-between; align-items: baseline; padding-top: 9px; border-top: 1px solid var(--gp-line); }}
  .merch-sum {{ font-family: var(--mono); font-size: 14.5px; font-weight: 700; color: var(--gp-ink); }}
  .merch-cnt {{ font-family: var(--mono); font-size: 11px; color: var(--gp-muted); }}

  /* Geoproje Formal Table */
  .controls {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }}
  input[type="search"], select {{
    background: var(--gp-white); border: 1px solid var(--gp-line); color: var(--gp-ink);
    padding: 9px 13px; font-family: var(--sans); font-size: 13px; outline: none;
  }}
  input[type="search"] {{ flex: 1; min-width: 240px; }}
  input[type="search"]:focus, select:focus {{ border-color: var(--gp-navy); }}
  table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
  thead tr {{ background: var(--gp-navy); color: var(--gp-white); }}
  th {{
    text-align: left; padding: 10px 12px; font-family: var(--mono); font-size: 10.5px;
    text-transform: uppercase; font-weight: 600; letter-spacing: 0.04em;
  }}
  td {{ text-align: left; padding: 9px 12px; border-bottom: 1px solid var(--gp-line); }}
  tbody tr:nth-child(even) {{ background: var(--gp-band); }}
  td.num, th.num {{ text-align: right; font-family: var(--mono); font-variant-numeric: tabular-nums; }}
  .status-sq {{ display: inline-block; width: 8px; height: 8px; margin-right: 6px; background: var(--gp-accent); border: 1px solid var(--gp-ink); }}
  footer {{
    max-width: 1320px; margin: 0 auto 40px; padding: 14px 24px 0; border-top: 1px solid var(--gp-line);
    display: flex; justify-content: space-between; font-family: var(--mono); font-size: 11px; color: var(--gp-muted);
  }}
</style>
</head>
<body>

<nav class="topbar">
  <div class="topbar-inner">
    <div style="display:flex;align-items:center;gap:16px">
      {logo_html}
      <div class="doc-id">ARŞİV · 2017–2026 KREDİ KARTI ANALİZİ</div>
    </div>
    <div class="active-chips" id="activeChips"></div>
    <div class="mode-switch" id="modeSwitch">
      <button class="mode-btn active" data-mode="tufe">TÜFE Reel</button>
      <button class="mode-btn" data-mode="ufe">Yİ-ÜFE (TEFE)</button>
      <button class="mode-btn" data-mode="nominal">Nominal ₺</button>
    </div>
  </div>
  <div class="scroll-bar" id="scrollBar"></div>
</nav>

<div class="hero-wrap">
  <section class="hero">
    <div class="hero-copy">
      <div class="yellow-bar"></div>
      <div class="kicker" id="heroKicker">EKSTRE ANALİZİ · ENFLASYON ENDEKSLİ</div>
      <h1>Nominal Büyüdü. Peki gerçek alım gücün?</h1>
      <p class="hero-lead">Kredi kartı ekstrelerinden çıkarılan harcama topografyası: nominal tutarlar ile TÜFE / Yİ-ÜFE reel alım gücü arasındaki fark.</p>
      <div class="hero-strip" id="heroStrip"></div>
      <a href="#bolum-hikaye" class="hero-cta">ANALİZİ İNCELE ↓</a>
    </div>
    <div id="three-stage">
      <div class="cam-presets">
        <button class="cam-btn active" data-cam="iso">İzometrik</button>
        <button class="cam-btn" data-cam="front">Ön Profil</button>
        <button class="cam-btn" data-cam="top">Kuşbakışı</button>
        <button class="cam-btn" data-cam="reset">Tümü</button>
      </div>
      <div class="three-tooltip" id="threeTooltip"></div>
      <div class="three-hud" id="threeHud">Sürükle: Döndür · Sütuna tıkla: Yıla odaklan</div>
    </div>
  </section>
  <div class="cover-ribbon"></div>
</div>

<main class="container">
  <div class="sec-head" id="bolum-hikaye">
    <div>
      <div class="sec-kicker">BÖLÜM 01 · DÖRT PERDELİK ÖZET</div>
      <h2>10 yılın 4 kırılma noktası</h2>
      <p>Bir bölüme tıkla — 3D model ve tüm grafikler o döneme odaklansın</p>
    </div>
  </div>
  <section class="chapters" id="chapters"></section>

  <div class="sec-head">
    <div>
      <div class="sec-kicker">BÖLÜM 02 · ŞEKİL 2-1 · ENFLASYON MAKASI</div>
      <h2>Nominal vs TÜFE Reel vs Yİ-ÜFE (TEFE)</h2>
      <p>Üç seriyi aynı anda gör — nominal yanılsama ile gerçek alım gücü arasındaki taralı makas</p>
    </div>
    <div class="seg" id="divSeg">
      <button class="active" data-div="avg">Aylık Ortalama</button>
      <button data-div="total">Yıllık Toplam</button>
    </div>
  </div>
  <div class="card">
    <div class="svg-box">
      <svg id="divSvg" class="viz" viewBox="0 0 960 340"></svg>
      <div class="viz-tooltip" id="divTip"></div>
    </div>
    <div class="legend-row">
      <span class="leg-item"><span class="leg-swatch" style="background:#1a2332"></span>TÜFE Reel (Kasım 2026 ₺)</span>
      <span class="leg-item"><span class="leg-swatch" style="background:#f5c518"></span>Yİ-ÜFE / TEFE Reel</span>
      <span class="leg-item"><span class="leg-swatch" style="background:#5b6472;border-style:dashed"></span>Nominal (Cari ₺)</span>
    </div>
  </div>

  <div class="grid-2">
    <div class="card" style="margin-bottom:0">
      <div class="card-head">
        <div>
          <div class="sec-kicker">BÖLÜM 03 · ŞEKİL 3-1 · KATEGORİ GÖÇÜ</div>
          <div class="card-title">10 yıllık alışkanlık nehri</div>
        </div>
        <div class="seg" id="riverSeg">
          <button class="active" data-river="pct">% Pay</button>
          <button data-river="abs">Reel ₺</button>
        </div>
      </div>
      <div class="svg-box">
        <svg id="riverSvg" class="viz" viewBox="0 0 560 280"></svg>
        <div class="viz-tooltip" id="riverTip"></div>
      </div>
      <div class="legend-row" id="riverLegend"></div>
    </div>

    <div class="card" style="margin-bottom:0">
      <div class="card-head">
        <div>
          <div class="sec-kicker">BÖLÜM 04 · ŞEKİL 4-1 · MEVSİMSELLİK</div>
          <div class="card-title">10×12 aylık yoğunluk matrisi</div>
        </div>
        <div class="seg" id="heatSeg">
          <button class="active" data-heat="sum">Harcama</button>
          <button data-heat="cnt">İşlem</button>
        </div>
      </div>
      <div class="svg-box">
        <svg id="heatSvg" class="viz" viewBox="0 0 520 295"></svg>
        <div class="viz-tooltip" id="heatTip"></div>
      </div>
      <div class="legend-row" style="font-size:11px">
        <span class="leg-item"><span class="leg-swatch" style="background:#f2f4f7"></span>Düşük</span>
        <span class="leg-item"><span class="leg-swatch" style="background:#c9d0d8"></span>Orta</span>
        <span class="leg-item"><span class="leg-swatch" style="background:#1a2332"></span>Yüksek</span>
        <span class="leg-item"><span class="leg-swatch" style="background:#f5c518"></span>En Yoğun (%10)</span>
      </div>
    </div>
  </div>

  <div class="sec-head">
    <div>
      <div class="sec-kicker">BÖLÜM 05 · MARKA VİTRİNİ</div>
      <h2>En çok harcama yapılan markalar</h2>
      <p id="merchSub">Seçili dönemdeki ilk 12 üye işyeri</p>
    </div>
  </div>
  <section class="merch-grid" id="merchGrid"></section>

  <div class="sec-head">
    <div>
      <div class="sec-kicker">BÖLÜM 06 · TABLO 6-1 · KAYIT ARŞİVİ</div>
      <h2>İşlem gezgini</h2>
      <p id="txCount">Tüm yıllardan anlık arama</p>
    </div>
  </div>
  <div class="card" style="overflow-x:auto">
    <div class="controls">
      <input type="search" id="searchBox" placeholder="Mağaza veya işlem ara..." />
      <select id="catFilter"><option value="all">Tüm Kategoriler</option></select>
    </div>
    <table>
      <thead>
        <tr><th>Tarih</th><th>İşyeri</th><th>Kategori</th><th>Kart</th><th class="num">Cari ₺</th><th class="num">Seçili Mod</th></tr>
      </thead>
      <tbody id="txBody"></tbody>
    </table>
  </div>
</main>

<footer>
  <span>GEOPROJE Tasarım Sistemi · IBM Plex Sans & Mono · #17170F / #1A2332 / #F5C518</span>
  <span>Veri Kaynağı: İş Bankası Ekstreleri & TÜİK (2017–2026)</span>
</footer>

<script>
const RAW_TXNS = {tx_json};
// Geoproje restrained engineering palette (Navy, Charcoal, Slate, Yellow Accent, Muted)
const CAT_PALETTE = {{
  "E-Ticaret & Alışveriş": "#1a2332",
  "Market & Gıda": "#2d3b4e",
  "Akaryakıt & Ulaşım": "#475569",
  "Restoran & Kafe": "#f5c518",
  "Fatura & Abonelik": "#d4a60a",
  "Eğitim & Kurum": "#64748b",
  "Sağlık & Eczane": "#94a3b8",
  "Diğer": "#cbd5e1"
}};
const CATS = Object.keys(CAT_PALETTE);
const MONTHS_TR = ["Oca","Şub","Mar","Nis","May","Haz","Tem","Ağu","Eyl","Eki","Kas","Ara"];

function cleanTxns(raw) {{
  const noiseRe = /Sayfa\\s+\\d+\\s*\\/\\s*\\d+|EKSTRENIZDEKI\\s+USD\\/EUR|Bu bildirim|İŞLEM\\s+TARİHİ/i;
  return raw.filter(t => t.amount > 0.05 && !noiseRe.test(t.raw_desc)).map(t => {{
    let m = t.merchant, cat = t.category;
    if (/YEMEK\\s*SEPET|YEMEKPAY/i.test(m)) {{ m = "YEMEKSEPETİ"; cat = "Restoran & Kafe"; }}
    else if (/GET[İI]R/i.test(m)) {{ m = "GETİR"; cat = "Market & Gıda"; }}
    else if (/MIGROS/i.test(m)) {{ m = m.includes("MJET") ? "MIGROS MJET" : "MIGROS"; cat = "Market & Gıda"; }}
    else if (/AMAZON\\s*TURKEY/i.test(m)) {{ m = "AMAZON TÜRKİYE"; cat = "E-Ticaret & Alışveriş"; }}
    else if (/TRENDYOL/i.test(m)) {{ m = "TRENDYOL"; cat = "E-Ticaret & Alışveriş"; }}
    else if (/IKEA/i.test(m)) {{ m = "IKEA KARTAL"; cat = "E-Ticaret & Alışveriş"; }}
    return {{ ...t, merchant: m, category: cat }};
  }});
}}

const TXNS = cleanTxns(RAW_TXNS);
const YEARS = [...new Set(TXNS.map(t => t.year))].sort();
const monthsIn = y => Math.max(1, new Set(TXNS.filter(t => t.year === y).map(t => t.ym)).size);
// Geoproje number format: period decimal, comma thousands, trailing ₺
const fmt = n => Math.round(n).toLocaleString("en-US") + " ₺";
const fmtK = n => n >= 1e6 ? (n/1e6).toFixed(2) + "M" : Math.round(n/1e3) + "K";
const fmtDec = n => n.toLocaleString("en-US", {{ minimumFractionDigits: 2, maximumFractionDigits: 2 }}) + " ₺";

const state = {{ mode: "tufe", year: "all", ym: null, cat: "all", divMode: "avg", riverMode: "pct", heatMode: "sum" }};
const valOf = (t, mode = state.mode) => mode === "tufe" ? t.amount_tufe : (mode === "ufe" ? t.amount_ufe : t.amount);

window.addEventListener("scroll", () => {{
  const max = document.documentElement.scrollHeight - window.innerHeight;
  document.getElementById("scrollBar").style.width = (max > 0 ? (window.scrollY / max * 100) : 0) + "%";
}});

document.querySelectorAll("#modeSwitch .mode-btn").forEach(b => b.addEventListener("click", () => {{
  document.querySelectorAll("#modeSwitch .mode-btn").forEach(x => x.classList.remove("active"));
  b.classList.add("active");
  state.mode = b.dataset.mode;
  renderAll();
}}));
document.querySelectorAll("#divSeg button").forEach(b => b.addEventListener("click", () => {{
  document.querySelectorAll("#divSeg button").forEach(x => x.classList.remove("active"));
  b.classList.add("active");
  state.divMode = b.dataset.div;
  renderDivergence();
}}));
document.querySelectorAll("#riverSeg button").forEach(b => b.addEventListener("click", () => {{
  document.querySelectorAll("#riverSeg button").forEach(x => x.classList.remove("active"));
  b.classList.add("active");
  state.riverMode = b.dataset.river;
  renderRiver();
}}));
document.querySelectorAll("#heatSeg button").forEach(b => b.addEventListener("click", () => {{
  document.querySelectorAll("#heatSeg button").forEach(x => x.classList.remove("active"));
  b.classList.add("active");
  state.heatMode = b.dataset.heat;
  renderHeatmap();
}}));
document.querySelectorAll("#chapters .chap").forEach(c => c.addEventListener("click", () => selectYear(c.dataset.year)));

const catSelect = document.getElementById("catFilter");
CATS.forEach(c => {{
  const o = document.createElement("option");
  o.value = c; o.textContent = c; catSelect.appendChild(o);
}});
catSelect.addEventListener("change", () => {{ state.cat = catSelect.value; renderAll(); }});
document.getElementById("searchBox").addEventListener("input", renderExplorer);

function selectYear(y) {{
  state.ym = null;
  state.year = (state.year === y && y !== "all") ? "all" : y;
  document.querySelectorAll("#chapters .chap").forEach(c => c.classList.toggle("active", c.dataset.year === state.year));
  if (state.year !== "all") flyToYear(state.year); else setCameraPreset("iso");
  renderAll();
}}
function selectMonth(ym) {{
  state.ym = state.ym === ym ? null : ym;
  if (state.ym) state.year = ym.split("-")[0];
  renderAll();
}}
function selectCat(c) {{
  state.cat = state.cat === c ? "all" : c;
  catSelect.value = state.cat;
  renderAll();
}}
function getFilteredTxns() {{
  return TXNS.filter(t => {{
    if (state.year !== "all" && t.year !== state.year) return false;
    if (state.ym && t.ym !== state.ym) return false;
    if (state.cat !== "all" && t.category !== state.cat) return false;
    return true;
  }});
}}

function renderChips() {{
  const chips = [];
  if (state.year !== "all") chips.push(`<span class="chip" onclick="selectYear('all')">Yıl: ${{state.year}} ×</span>`);
  if (state.ym) chips.push(`<span class="chip accent" onclick="selectMonth('${{state.ym}}')">Ay: ${{state.ym}} ×</span>`);
  if (state.cat !== "all") chips.push(`<span class="chip" onclick="selectCat('${{state.cat}}')">${{state.cat}} ×</span>`);
  document.getElementById("activeChips").innerHTML = chips.join("");
}}

function renderHero() {{
  if (!YEARS.length) return;
  const firstY = YEARS[0], lastY = YEARS[YEARS.length - 1];
  const totalReel = TXNS.reduce((a, b) => a + b.amount_tufe, 0);
  const fRows = TXNS.filter(t => t.year === firstY);
  const fNom = fRows.reduce((a, b) => a + b.amount, 0);
  const fTufe = fRows.reduce((a, b) => a + b.amount_tufe, 0);
  const multFirst = fNom ? (fTufe / fNom) : 1;
  const avgFirst = fRows.reduce((a, b) => a + valOf(b), 0) / monthsIn(firstY);
  const avgLast = TXNS.filter(t => t.year === lastY).reduce((a, b) => a + valOf(b), 0) / monthsIn(lastY);
  const diffPct = avgFirst ? ((avgLast - avgFirst) / avgFirst * 100) : 0;

  document.getElementById("heroKicker").textContent = `${{YEARS.length}} YIL (${{firstY}}–${{lastY}}) · ENFLASYON ENDEKSLİ`;
  document.getElementById("heroStrip").innerHTML = `
    <div class="h-kpi">
      <div class="l">${{YEARS.length}} Yıl Reel Hacim</div>
      <div class="v">${{fmtK(totalReel)}} ₺</div>
      <div class="s">${{TXNS.length}} işlem</div>
    </div>
    <div class="h-kpi">
      <div class="l">Enflasyon Makası</div>
      <div class="v">${{multFirst.toFixed(1)}}×</div>
      <div class="s">${{firstY}} 1 ₺ → ${{lastY}} ₺</div>
    </div>
    <div class="h-kpi">
      <div class="l">${{firstY}} → ${{lastY}} Reel</div>
      <div class="v">${{diffPct >= 0 ? '+' : ''}}${{diffPct.toFixed(0)}}%</div>
      <div class="s">Aylık ort. değişim</div>
    </div>
  `;
}}

function renderDivergence() {{
  const svg = document.getElementById("divSvg");
  const W = 960, H = 340, pad = {{ l: 64, r: 28, t: 28, b: 68 }};
  const pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;

  const data = YEARS.map(y => {{
    const rows = TXNS.filter(t => t.year === y);
    const m = state.divMode === "avg" ? monthsIn(y) : 1;
    const nom = rows.reduce((a, b) => a + b.amount, 0) / m;
    const tufe = rows.reduce((a, b) => a + b.amount_tufe, 0) / m;
    const ufe = rows.reduce((a, b) => a + b.amount_ufe, 0) / m;
    const mult = nom ? (tufe / nom) : 1;
    return {{ y, nom, tufe, ufe, mult }};
  }});

  const maxV = Math.max(...data.flatMap(d => [d.nom, d.tufe, d.ufe]), 1) * 1.12;
  const xAt = i => pad.l + (i / Math.max(1, data.length - 1)) * pw;
  const yAt = v => pad.t + ph - (v / maxV) * ph;

  const pathOf = key => data.map((d, i) => `${{i === 0 ? "M" : "L"}}${{xAt(i).toFixed(1)}},${{yAt(d[key]).toFixed(1)}}`).join(" ");
  const gapPoly = data.map((d, i) => `${{xAt(i).toFixed(1)}},${{yAt(d.tufe).toFixed(1)}}`).join(" ") + " " +
    [...data].reverse().map((d, i) => `${{xAt(data.length - 1 - i).toFixed(1)}},${{yAt(d.nom).toFixed(1)}}`).join(" ");

  const ticks = [0, 0.25, 0.5, 0.75, 1].map(f => {{
    const v = maxV * f, y = yAt(v);
    return `<line x1="${{pad.l}}" y1="${{y}}" x2="${{W - pad.r}}" y2="${{y}}" stroke="#e2e8f0" stroke-dasharray="3 3"/>
      <text x="${{pad.l - 10}}" y="${{y + 4}}" text-anchor="end" font-family="IBM Plex Mono" font-size="10.5" fill="#5b6472">${{fmtK(v)}}</text>`;
  }}).join("");

  const maxMult = Math.max(...data.map(d => d.mult));
  const multBars = data.map((d, i) => {{
    const bw = 22, bh = (d.mult / maxMult) * 26;
    const x = xAt(i) - bw / 2, y = H - 16 - bh;
    return `<rect x="${{x}}" y="${{y}}" width="${{bw}}" height="${{bh}}" fill="#1a2332" opacity="0.14"/>
      <text x="${{xAt(i)}}" y="${{H - 3}}" text-anchor="middle" font-family="IBM Plex Mono" font-size="9.5" fill="#5b6472">${{d.mult.toFixed(1)}}×</text>`;
  }}).join("");

  const points = data.map((d, i) => `
    <g class="div-pt" data-idx="${{i}}" style="cursor:pointer">
      <circle cx="${{xAt(i)}}" cy="${{yAt(d.tufe)}}" r="5" fill="#1a2332" stroke="#fff" stroke-width="2"/>
      <circle cx="${{xAt(i)}}" cy="${{yAt(d.ufe)}}" r="4" fill="#f5c518" stroke="#17170f" stroke-width="1"/>
      <circle cx="${{xAt(i)}}" cy="${{yAt(d.nom)}}" r="4" fill="#5b6472" stroke="#fff" stroke-width="1.5"/>
      <text x="${{xAt(i)}}" y="${{pad.t + ph + 18}}" text-anchor="middle" font-family="IBM Plex Mono" font-size="11" font-weight="${{state.year===d.y?'700':'500'}}" fill="#17170f">${{d.y}}</text>
      <rect x="${{xAt(i) - 48}}" y="${{pad.t}}" width="96" height="${{ph}}" fill="transparent"/>
    </g>
  `).join("");

  svg.innerHTML = `
    <defs>
      <pattern id="hatch" width="6" height="6" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">
        <line x1="0" y1="0" x2="0" y2="6" stroke="#1a2332" stroke-width="1.3" opacity="0.10"/>
      </pattern>
    </defs>
    ${{ticks}}
    <polygon points="${{gapPoly}}" fill="url(#hatch)"/>
    <path d="${{pathOf('nom')}}" fill="none" stroke="#5b6472" stroke-width="2" stroke-dasharray="5 4"/>
    <path d="${{pathOf('ufe')}}" fill="none" stroke="#17170f" stroke-width="4.2"/>
    <path d="${{pathOf('ufe')}}" fill="none" stroke="#f5c518" stroke-width="2.4"/>
    <path d="${{pathOf('tufe')}}" fill="none" stroke="#1a2332" stroke-width="3.2"/>
    ${{multBars}}
    <line id="divCross" x1="0" y1="${{pad.t}}" x2="0" y2="${{pad.t + ph}}" stroke="#17170f" stroke-width="1" stroke-dasharray="3 3" opacity="0"/>
    ${{points}}
  `;

  const tip = document.getElementById("divTip");
  const cross = document.getElementById("divCross");
  svg.querySelectorAll(".div-pt").forEach(g => {{
    const d = data[+g.dataset.idx];
    const x = xAt(+g.dataset.idx);
    g.addEventListener("mouseenter", () => {{
      cross.setAttribute("x1", x); cross.setAttribute("x2", x); cross.setAttribute("opacity", "1");
      tip.style.opacity = "1";
      tip.style.left = Math.min(82, Math.max(18, x / W * 100)) + "%";
      tip.style.top = "14px";
      tip.innerHTML = `
        <div style="font-family:var(--mono);color:#f5c518;font-weight:700">${{d.y}} (${{state.divMode==='avg'?'Aylık Ort.':'Yıllık Toplam'}})</div>
        <div>TÜFE Reel: <strong>${{fmt(d.tufe)}}</strong></div>
        <div>Yİ-ÜFE Reel: <strong>${{fmt(d.ufe)}}</strong></div>
        <div>Nominal: <strong>${{fmt(d.nom)}}</strong></div>
        <div style="font-family:var(--mono);font-size:10.5px;color:#c9d0d8;margin-top:3px">Çarpan: ${{d.mult.toFixed(2)}}×</div>
      `;
    }});
    g.addEventListener("mouseleave", () => {{ cross.setAttribute("opacity", "0"); tip.style.opacity = "0"; }});
    g.addEventListener("click", () => selectYear(d.y));
  }});
}}

function renderRiver() {{
  const svg = document.getElementById("riverSvg");
  const W = 560, H = 280, pad = {{ l: 42, r: 16, t: 14, b: 28 }};
  const pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;

  const byY = YEARS.map(y => {{
    const rows = TXNS.filter(t => t.year === y);
    const tot = rows.reduce((a, b) => a + valOf(b), 0) || 1;
    const obj = {{ y, tot }};
    CATS.forEach(c => {{
      const s = rows.filter(r => r.category === c).reduce((a, b) => a + valOf(b), 0);
      obj[c] = state.riverMode === "pct" ? (s / tot * 100) : s;
    }});
    return obj;
  }});

  const maxStack = state.riverMode === "pct" ? 100 : Math.max(...byY.map(d => d.tot), 1) * 1.05;
  const xAt = i => pad.l + (i / Math.max(1, YEARS.length - 1)) * pw;
  const yAt = v => pad.t + ph - (v / maxStack) * ph;

  let acc = YEARS.map(() => 0);
  const layers = CATS.map(c => {{
    const lower = [...acc];
    const upper = acc.map((a, i) => a + byY[i][c]);
    acc = upper;
    const topPts = upper.map((v, i) => [xAt(i), yAt(v)]);
    const botPts = lower.map((v, i) => [xAt(i), yAt(v)]).reverse();
    const path = "M" + topPts.map(p => p[0].toFixed(1)+","+p[1].toFixed(1)).join(" L") +
      " L" + botPts.map(p => p[0].toFixed(1)+","+p[1].toFixed(1)).join(" L") + " Z";
    return {{ c, path, color: CAT_PALETTE[c] }};
  }});

  const xLabels = YEARS.map((y, i) => `<text x="${{xAt(i)}}" y="${{H - 6}}" text-anchor="middle" font-family="IBM Plex Mono" font-size="10" fill="#5b6472">${{y.slice(2)}}</text>`).join("");
  const yLabels = [0, 0.5, 1].map(f => {{
    const v = maxStack * f;
    return `<text x="${{pad.l - 6}}" y="${{yAt(v) + 3}}" text-anchor="end" font-family="IBM Plex Mono" font-size="9.5" fill="#5b6472">${{state.riverMode==='pct' ? Math.round(v)+'%' : fmtK(v)}}</text>`;
  }}).join("");

  svg.innerHTML = `${{yLabels}}${{xLabels}}` + layers.map(l => `
    <path class="river-band" data-cat="${{l.c}}" d="${{l.path}}" fill="${{l.color}}" opacity="${{state.cat==='all'||state.cat===l.c ? 0.90 : 0.2}}" style="cursor:pointer"/>
  `).join("");

  const tip = document.getElementById("riverTip");
  svg.querySelectorAll(".river-band").forEach(p => {{
    const c = p.dataset.cat;
    p.addEventListener("mouseenter", () => {{
      svg.querySelectorAll(".river-band").forEach(x => x.setAttribute("opacity", x.dataset.cat === c ? "1" : "0.22"));
      const pFirst = byY[0][c], pMid = (byY.find(d => d.y === "2022") || byY[Math.floor(byY.length / 2)])[c], pLast = byY[byY.length - 1][c];
      const f = v => state.riverMode === "pct" ? v.toFixed(1) + "%" : fmt(v);
      tip.style.opacity = "1"; tip.style.left = "50%"; tip.style.top = "8px";
      tip.innerHTML = `<div style="font-weight:700;color:#f5c518">${{c}}</div>
        <div style="font-family:var(--mono);font-size:11px">${{byY[0].y}}: ${{f(pFirst)}} → ${{(byY.find(d => d.y === "2022") || byY[Math.floor(byY.length / 2)]).y}}: ${{f(pMid)}} → ${{byY[byY.length - 1].y}}: ${{f(pLast)}}</div>`;
    }});
    p.addEventListener("mouseleave", () => {{
      tip.style.opacity = "0";
      svg.querySelectorAll(".river-band").forEach(x => x.setAttribute("opacity", state.cat==='all'||state.cat===x.dataset.cat ? "0.90" : "0.2"));
    }});
    p.addEventListener("click", () => selectCat(c));
  }});

  document.getElementById("riverLegend").innerHTML = CATS.map(c => `
    <span class="leg-item" onclick="selectCat('${{c}}')" style="opacity:${{state.cat==='all'||state.cat===c?1:0.4}}">
      <span class="leg-swatch" style="background:${{CAT_PALETTE[c]}}"></span>${{c.split(" ")[0]}}
    </span>
  `).join("");
}}

function renderHeatmap() {{
  const svg = document.getElementById("heatSvg");
  const W = 520, H = 295, pad = {{ l: 42, r: 8, t: 22, b: 8 }};
  const cw = 36, ch = 22, gap = 3;

  const cells = [];
  YEARS.forEach((y, r) => {{
    for (let m = 1; m <= 12; m++) {{
      const ym = `${{y}}-${{String(m).padStart(2, "0")}}`;
      const missing = (y === "2017" && m < 3) || (y === "2026" && m === 12);
      const rows = TXNS.filter(t => t.ym === ym);
      const sum = rows.reduce((a, b) => a + valOf(b), 0);
      const val = state.heatMode === "cnt" ? rows.length : sum;
      cells.push({{ r, m: m - 1, y, ym, missing, val, sum, cnt: rows.length }});
    }}
  }});

  const vals = cells.filter(c => !c.missing && c.val > 0).map(c => c.val).sort((a, b) => a - b);
  const p90 = vals[Math.floor(vals.length * 0.9)] || 1;
  const p60 = vals[Math.floor(vals.length * 0.6)] || 1;
  const p30 = vals[Math.floor(vals.length * 0.3)] || 1;
  const colorOf = c => {{
    if (c.missing) return "url(#naHatch)";
    if (c.val === 0) return "#f2f4f7";
    if (c.val >= p90) return "#f5c518";
    if (c.val >= p60) return "#1a2332";
    if (c.val >= p30) return "#5b6472";
    return "#c9d0d8";
  }};

  const colHdrs = MONTHS_TR.map((m, i) => `<text x="${{pad.l + i*(cw+gap) + cw/2}}" y="14" text-anchor="middle" font-family="IBM Plex Mono" font-size="9.5" fill="#5b6472">${{m}}</text>`).join("");
  const rowHdrs = YEARS.map((y, r) => `<text x="36" y="${{pad.t + r*(ch+gap) + 15}}" text-anchor="end" font-family="IBM Plex Mono" font-size="10.5" font-weight="${{state.year===y?'700':'500'}}" fill="#17170f">${{y}}</text>`).join("");

  const rects = cells.map((c, idx) => {{
    const x = pad.l + c.m * (cw + gap), y = pad.t + c.r * (ch + gap);
    const sel = state.ym === c.ym;
    return `<rect class="hm-cell" data-idx="${{idx}}" x="${{x}}" y="${{y}}" width="${{cw}}" height="${{ch}}"
      fill="${{colorOf(c)}}" stroke="${{sel ? '#17170f' : '#c9d0d8'}}" stroke-width="${{sel ? 2 : 0.5}}" style="cursor:${{c.missing?'default':'pointer'}}"/>`;
  }}).join("");

  svg.innerHTML = `
    <defs>
      <pattern id="naHatch" width="5" height="5" patternTransform="rotate(45)" patternUnits="userSpaceOnUse">
        <rect width="5" height="5" fill="#ffffff"/>
        <line x1="0" y1="0" x2="0" y2="5" stroke="#c9d0d8" stroke-width="1.4"/>
      </pattern>
    </defs>
    ${{colHdrs}}${{rowHdrs}}${{rects}}
  `;

  const tip = document.getElementById("heatTip");
  svg.querySelectorAll(".hm-cell").forEach(el => {{
    const c = cells[+el.dataset.idx];
    if (c.missing) return;
    el.addEventListener("mouseenter", () => {{
      tip.style.opacity = "1"; tip.style.left = "50%"; tip.style.top = "4px";
      tip.innerHTML = `<div style="font-family:var(--mono);color:#f5c518;font-weight:700">${{c.ym}}</div>
        <div>${{fmt(c.sum)}} · ${{c.cnt}} işlem</div>`;
    }});
    el.addEventListener("mouseleave", () => tip.style.opacity = "0");
    el.addEventListener("click", () => selectMonth(c.ym));
  }});
}}

function renderMerchants() {{
  const cur = getFilteredTxns();
  const label = state.ym ? state.ym : (state.year === "all" ? (YEARS.length ? `${{YEARS[0]}}–${{YEARS[YEARS.length - 1]}}` : "Tümü") : state.year);
  document.getElementById("merchSub").textContent = `${{label}} dönemindeki ilk 12 üye işyeri`;

  const mMap = new Map();
  cur.forEach(t => {{
    const p = mMap.get(t.merchant) || {{ merchant: t.merchant, cat: t.category, cnt: 0, sum: 0 }};
    p.cnt += 1; p.sum += valOf(t);
    mMap.set(t.merchant, p);
  }});
  const top12 = [...mMap.values()].sort((a, b) => b.sum - a.sum).slice(0, 12);
  document.getElementById("merchGrid").innerHTML = top12.map((m, i) => `
    <div class="merch-card">
      <div>
        <div class="merch-rank">#${{i + 1}} · ${{m.cat}}</div>
        <div class="merch-name">${{m.merchant}}</div>
      </div>
      <div class="merch-foot">
        <span class="merch-sum">${{fmt(m.sum)}}</span>
        <span class="merch-cnt">${{m.cnt}} işlem</span>
      </div>
    </div>
  `).join("");
}}

function renderExplorer() {{
  const q = document.getElementById("searchBox").value.trim().toLocaleLowerCase("tr");
  let rows = getFilteredTxns();
  if (q) rows = rows.filter(t => t.merchant.toLocaleLowerCase("tr").includes(q) || t.raw_desc.toLocaleLowerCase("tr").includes(q));
  rows = [...rows].sort((a, b) => b.ym.localeCompare(a.ym) || b.date.localeCompare(a.date));
  document.getElementById("txCount").textContent = rows.length > 150 ? `${{rows.length}} işlemden ilk 150'si gösteriliyor` : `${{rows.length}} işlem listeleniyor`;
  document.getElementById("txBody").innerHTML = rows.slice(0, 150).map(t => `
    <tr>
      <td>${{t.date}}</td>
      <td><strong>${{t.merchant}}</strong></td>
      <td><span class="status-sq"></span>${{t.category}}</td>
      <td>*${{t.card}}</td>
      <td class="num">${{fmtDec(t.amount)}}</td>
      <td class="num"><strong>${{fmtDec(valOf(t))}}</strong></td>
    </tr>
  `).join("");
}}

function renderChapters() {{
  const byY = YEARS.map(y => {{
    const rows = TXNS.filter(t => t.year === y);
    return {{ y, cnt: rows.length, nom: rows.reduce((a, b) => a + b.amount, 0), val: rows.reduce((a, b) => a + valOf(b), 0), avg: rows.reduce((a, b) => a + valOf(b), 0) / monthsIn(y) }};
  }});
  if (!byY.length) return;
  const first = byY[0], last = byY[byY.length - 1];
  const peak = [...byY].sort((a, b) => b.val - a.val)[0];
  const low = [...byY].sort((a, b) => a.val - b.val)[0];
  const cards = [
    {{ y: first.y, k: `PERDE 01 · ${{first.y}} BAŞLANGIÇ`, h: "İlk dönem sepeti", p: `${{first.y}} yılında ${{first.cnt}} işlemle ${{fmt(first.nom)}} cari, ${{fmt(first.val)}} güncel alım gücü.` }},
    {{ y: low.y, k: `PERDE 02 · ${{low.y}} EN DÜŞÜK`, h: "En sakin harcama yılı", p: `${{low.cnt}} işlemle reel harcama ${{fmt(low.val)}} seviyesinde kaldı.` }},
    {{ y: peak.y, k: `PERDE 03 · ${{peak.y}} ZİRVE`, h: "En yüksek tüketim yılı", p: `${{peak.cnt}} işlem ve ${{fmt(peak.val)}} reel hacimle dönemin zirvesi.` }},
    {{ y: last.y, k: `PERDE 04 · ${{last.y}} GÜNCEL`, h: "Son dönem dengesi", p: `${{last.cnt}} işlemle ${{fmt(last.nom)}} cari, ${{fmt(last.val)}} reel harcama.` }}
  ];
  document.getElementById("chapters").innerHTML = cards.map(c => `
    <article class="chap ${{state.year === c.y ? 'active' : ''}}" onclick="selectYear('${{c.y}}')">
      <div class="chap-k">${{c.k}}</div>
      <h3>${{c.h}}</h3>
      <p>${{c.p}}</p>
    </article>
  `).join("");
}}

function renderAll() {{
  renderChapters();
  renderChips();
  renderHero();
  renderDivergence();
  renderRiver();
  renderHeatmap();
  renderMerchants();
  renderExplorer();
  updateThreeScene();
}}

// === Three.js Architectural Light-Mode Topography (Navy #1A2332 + Yellow #F5C518 + White #FFFFFF) ===
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
let threeCtx = null;
const camPresets = {{
  iso: {{ theta: -0.32, phi: 1.04, radius: 13.5, lookX: 0 }},
  front: {{ theta: 0.0, phi: 1.30, radius: 12.8, lookX: 0 }},
  top: {{ theta: 0.0, phi: 0.34, radius: 14.8, lookX: 0 }},
}};
let camTarget = {{ ...camPresets.iso }};
let camCur = {{ ...camPresets.iso }};

function setCameraPreset(name) {{
  const p = camPresets[name] || camPresets.iso;
  camTarget = {{ ...p }};
  document.querySelectorAll(".cam-btn").forEach(b => b.classList.toggle("active", b.dataset.cam === name));
}}

function flyToYear(y) {{
  const idx = YEARS.indexOf(y);
  if (idx === -1) return;
  const xPos = (idx - (YEARS.length - 1) / 2) * 1.15;
  camTarget = {{ theta: -0.22, phi: 1.02, radius: 9.2, lookX: xPos }};
}}

document.querySelectorAll(".cam-btn").forEach(b => b.addEventListener("click", () => {{
  if (b.dataset.cam === "reset") {{
    state.year = "all"; state.ym = null;
    setCameraPreset("iso");
    renderAll();
  }} else {{
    setCameraPreset(b.dataset.cam);
  }}
}}));

function makeSprite(year, text) {{
  const c = document.createElement("canvas");
  c.width = 256; c.height = 96;
  const ctx = c.getContext("2d");
  ctx.clearRect(0, 0, 256, 96);
  ctx.fillStyle = "#1a2332";
  ctx.font = "700 32px 'IBM Plex Mono', monospace";
  ctx.textAlign = "center";
  ctx.fillText(year, 128, 38);
  ctx.fillStyle = "#5b6472";
  ctx.font = "600 24px 'IBM Plex Mono', monospace";
  ctx.fillText(text, 128, 74);
  const tex = new THREE.CanvasTexture(c);
  tex.needsUpdate = true;
  return tex;
}}

function initThree() {{
  const container = document.getElementById("three-stage");
  if (!window.THREE) {{
    document.getElementById("threeHud").textContent = "3D görünüm için internet bağlantısı gerekir";
    return;
  }}
  const w = container.clientWidth, h = container.clientHeight;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, w / h, 0.1, 100);
  const renderer = new THREE.WebGLRenderer({{ antialias: true, alpha: true }});
  renderer.setSize(w, h);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  container.appendChild(renderer.domElement);

  scene.add(new THREE.AmbientLight(0xffffff, 0.92));
  const dir = new THREE.DirectionalLight(0xffffff, 0.55);
  dir.position.set(6, 14, 9);
  scene.add(dir);

  // Light Engineering Topographic Terrain
  const tGeo = new THREE.PlaneGeometry(15, 7.5, 64, 32);
  tGeo.rotateX(-Math.PI / 2);
  const tMat = new THREE.MeshStandardMaterial({{
    vertexColors: true, roughness: 0.85, metalness: 0.05, transparent: true, opacity: 0.9
  }});
  const terrain = new THREE.Mesh(tGeo, tMat);
  scene.add(terrain);

  const terrainWire = new THREE.Mesh(tGeo, new THREE.MeshBasicMaterial({{ color: 0xc9d0d8, wireframe: true, transparent: true, opacity: 0.55 }}));
  terrainWire.position.y = 0.01;
  scene.add(terrainWire);

  // Nominal Trend Line
  const nomGeo = new THREE.BufferGeometry();
  const nomLine = new THREE.Line(nomGeo, new THREE.LineBasicMaterial({{ color: 0x5b6472 }}));
  scene.add(nomLine);

  const monoliths = [], hitMeshes = [];
  YEARS.forEach((y, i) => {{
    const x = (i - (YEARS.length - 1) / 2) * 1.15;
    const grp = new THREE.Group();
    grp.position.set(x, 0, 0);

    const boxGeo = new THREE.BoxGeometry(0.64, 1, 0.64);
    const mat = new THREE.MeshStandardMaterial({{ color: 0x1a2332, roughness: 0.4, metalness: 0.05, transparent: true, opacity: 0.92 }});
    const mesh = new THREE.Mesh(boxGeo, mat);
    mesh.userData = {{ year: y, idx: i }};
    grp.add(mesh);
    hitMeshes.push(mesh);

    const edges = new THREE.LineSegments(
      new THREE.EdgesGeometry(boxGeo),
      new THREE.LineBasicMaterial({{ color: 0x17170f, transparent: true, opacity: 0.65 }})
    );
    mesh.add(edges);

    const spMat = new THREE.SpriteMaterial({{ map: makeSprite(y, ""), transparent: true }});
    const sprite = new THREE.Sprite(spMat);
    sprite.scale.set(1.35, 0.5, 1);
    grp.add(sprite);

    const ring = new THREE.Mesh(
      new THREE.RingGeometry(0.45, 0.58, 32),
      new THREE.MeshBasicMaterial({{ color: 0xf5c518, side: THREE.DoubleSide, transparent: true, opacity: 0 }})
    );
    ring.rotation.x = -Math.PI / 2;
    ring.position.y = 0.03;
    grp.add(ring);

    scene.add(grp);
    monoliths.push({{ y, x, grp, mesh, edges, sprite, ring, targetH: 1, targetTerrainH: 0.2 }});
  }});

  let dragging = false, downPos = {{ x: 0, y: 0 }}, prev = {{ x: 0, y: 0 }}, hoveredYear = null;
  const raycaster = new THREE.Raycaster();
  const mouse = new THREE.Vector2();
  const tip = document.getElementById("threeTooltip");

  container.addEventListener("pointerdown", e => {{
    if (e.target.closest(".cam-presets")) return;
    dragging = true;
    tip.style.opacity = "0";
    downPos = {{ x: e.clientX, y: e.clientY }};
    prev = {{ x: e.clientX, y: e.clientY }};
  }});
  window.addEventListener("pointercancel", () => {{ dragging = false; }});
  window.addEventListener("pointerup", e => {{
    if (!dragging) return;
    dragging = false;
    if (Math.hypot(e.clientX - downPos.x, e.clientY - downPos.y) < 6 && hoveredYear) selectYear(hoveredYear);
  }});
  window.addEventListener("pointermove", e => {{
    if (dragging) {{
      camTarget.theta -= (e.clientX - prev.x) * 0.007;
      camTarget.phi = Math.max(0.28, Math.min(1.34, camTarget.phi - (e.clientY - prev.y) * 0.005));
      prev = {{ x: e.clientX, y: e.clientY }};
      return;
    }}
    const rect = renderer.domElement.getBoundingClientRect();
    if (e.clientX < rect.left || e.clientX > rect.right || e.clientY < rect.top || e.clientY > rect.bottom) {{
      hoveredYear = null; tip.style.opacity = "0"; return;
    }}
    mouse.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
    mouse.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(mouse, camera);
    const hits = raycaster.intersectObjects(hitMeshes);
    if (hits.length) {{
      const m = hits[0].object;
      hoveredYear = m.userData.year;
      container.style.cursor = "pointer";
      const rows = TXNS.filter(t => t.year === hoveredYear);
      const sum = rows.reduce((a, b) => a + valOf(b), 0);
      const topCat = [...rows.reduce((mp, r) => mp.set(r.category, (mp.get(r.category)||0) + valOf(r)), new Map()).entries()].sort((a,b)=>b[1]-a[1])[0]?.[0] || "";
      const worldTop = new THREE.Vector3(m.parent.position.x, m.scale.y + 0.4, 0);
      worldTop.project(camera);
      tip.style.left = ((worldTop.x * 0.5 + 0.5) * rect.width) + "px";
      tip.style.top = ((-worldTop.y * 0.5 + 0.5) * rect.height) + "px";
      tip.style.opacity = "1";
      tip.innerHTML = `<div class="tt-yr">${{hoveredYear}}</div>
        <div class="tt-val">${{fmt(sum)}}</div>
        <div class="tt-sub">${{rows.length}} işlem · ${{topCat}}</div>`;
    }} else {{
      hoveredYear = null;
      container.style.cursor = "grab";
      tip.style.opacity = "0";
    }}
  }});

  new ResizeObserver(() => {{
    const nw = container.clientWidth, nh = container.clientHeight;
    if (!nw || !nh) return;
    camera.aspect = nw / nh;
    camera.updateProjectionMatrix();
    renderer.setSize(nw, nh);
  }}).observe(container);

  threeCtx = {{ monoliths, tGeo, nomGeo }};
  updateThreeScene();

  function animate() {{
    requestAnimationFrame(animate);
    camCur.theta += (camTarget.theta - camCur.theta) * 0.08;
    camCur.phi += (camTarget.phi - camCur.phi) * 0.08;
    camCur.radius += (camTarget.radius - camCur.radius) * 0.08;
    camCur.lookX += (camTarget.lookX - camCur.lookX) * 0.08;

    camera.position.set(
      camCur.lookX + camCur.radius * Math.sin(camCur.phi) * Math.sin(camCur.theta),
      camCur.radius * Math.cos(camCur.phi),
      camCur.radius * Math.sin(camCur.phi) * Math.cos(camCur.theta)
    );
    camera.lookAt(camCur.lookX, 1.35, 0);

    monoliths.forEach(m => {{
      const s = m.mesh.scale.y + (m.targetH - m.mesh.scale.y) * 0.12;
      m.mesh.scale.y = s;
      m.mesh.position.y = s / 2;
      m.sprite.position.y = s + 0.42;
      const xz = hoveredYear === m.y ? 1.1 : 1.0;
      m.mesh.scale.x += (xz - m.mesh.scale.x) * 0.15;
      m.mesh.scale.z += (xz - m.mesh.scale.z) * 0.15;
    }});
    renderer.render(scene, camera);
  }}
  animate();
}}

function updateThreeScene() {{
  if (!threeCtx) return;
  const {{ monoliths, tGeo, nomGeo }} = threeCtx;
  const sums = YEARS.map(y => TXNS.filter(t => t.year === y).reduce((a, b) => a + valOf(b), 0));
  const noms = YEARS.map(y => TXNS.filter(t => t.year === y).reduce((a, b) => a + b.amount, 0));
  const maxS = Math.max(...sums, 1);
  const peakIdx = sums.indexOf(maxS);

  monoliths.forEach((m, i) => {{
    m.targetH = Math.max(0.35, (sums[i] / maxS) * 4.2);
    m.targetTerrainH = (sums[i] / maxS) * 0.95;
    m.sprite.material.map.dispose();
    m.sprite.material.map = makeSprite(m.y, fmtK(sums[i]));

    const isSel = state.year === m.y;
    const isPeak = i === peakIdx && state.year === "all";
    if (isSel || isPeak) {{
      m.mesh.material.color.setHex(0xf5c518);
      m.mesh.material.opacity = 0.95;
      m.ring.material.opacity = isSel ? 0.9 : 0.45;
    }} else {{
      m.mesh.material.color.setHex(state.year === "all" ? 0x1a2332 : 0xc9d0d8);
      m.mesh.material.opacity = state.year === "all" ? 0.9 : 0.45;
      m.ring.material.opacity = 0;
    }}
  }});

  const pos = tGeo.attributes.position;
  const colors = new Float32Array(pos.count * 3);
  const cLow = new THREE.Color(0xf2f4f7), cMid = new THREE.Color(0xc9d0d8), cHigh = new THREE.Color(0xf5c518);
  for (let i = 0; i < pos.count; i++) {{
    const px = pos.getX(i), pz = pos.getZ(i);
    let elev = 0;
    monoliths.forEach(m => {{
      const dx = px - m.x;
      elev += m.targetTerrainH * Math.exp(-(dx * dx * 0.55 + pz * pz * 0.35));
    }});
    pos.setY(i, elev);
    const t = Math.min(1, elev / 0.95);
    const c = t < 0.6 ? cLow.clone().lerp(cMid, t / 0.6) : cMid.clone().lerp(cHigh, (t - 0.6) / 0.4);
    colors[i*3] = c.r; colors[i*3+1] = c.g; colors[i*3+2] = c.b;
  }}
  tGeo.setAttribute("color", new THREE.BufferAttribute(colors, 3));
  pos.needsUpdate = true;
  tGeo.computeVertexNormals();

  const nomPts = noms.map((nv, i) => new THREE.Vector3(monoliths[i].x, Math.max(0.2, (nv / maxS) * 4.2), -1.3));
  nomGeo.setFromPoints(nomPts);
}}

renderAll();
initThree();
</script>
</body>
</html>
"""

with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html)
print("Generated Authentic Geoproje Landing Page:", HTML_PATH)
