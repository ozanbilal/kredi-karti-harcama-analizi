# Kredi Kartı Harcama Hikayesi (2017–2026 · Enflasyon Düzeltmeli)

İş Bankası kredi kartı ekstrelerinden (PDF) tüm harcamaları çıkarıp **TÜİK TÜFE** ve **Yİ-ÜFE (TEFE)** aylık/yıllık enflasyon oranlarıyla güncel TL'ye endeksleyen, **Geoproje Design2** estetiğinde **Three.js 3D + SVG** interaktif hikaye sayfası üreten araç seti.

> **Gizlilik:** `.gitignore` dosyası `data/` ve `dist/` klasörlerini hariç tutar; kişisel ekstre PDF'leriniz ve işlem geçmişiniz repoya yüklenmez.

## Başka Bir Hesap / Kişi İçin Nasıl Çalıştırılır?

Bu repoyu klonlayıp kendi yapay zeka asistanına şu komutu vermen yeterli:
> *"Bu repodaki script'leri kullanarak Gmail hesabımdan İş Bankası kredi kartı ekstrelerimi indir, analiz et ve HTML raporumu oluştur."*

### Manuel Adımlar
1. Ekstre PDF'lerini yıl klasörleri (`data/pdfs/2024/`, `data/pdfs/2025/`, `data/pdfs/2026/` vb.) altına koy.
2. PDF metinlerini çıkar (macOS, Swift `PDFKit` kullanır):
   ```bash
   swift scripts/extract_pdfs.swift data/pdfs data/text
   ```
3. İşlemleri ayrıştır ve TÜFE / Yİ-ÜFE (TEFE) enflasyon düzeltmesini hesapla:
   ```bash
   python3 scripts/parse_transactions.py data/text data/transactions.json
   ```
4. Geoproje Design2 + Three.js 3D landing page'i üret:
   ```bash
   python3 scripts/build_landing.py data/transactions.json dist/index.html
   open dist/index.html
   ```
