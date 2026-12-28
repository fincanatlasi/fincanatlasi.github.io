#!/usr/bin/env python3
"""Rehber sayfası: /rehber/el-fali-nasil-bakilir/

Kullanım (depo kökünden):  python3 scripts/el_fali.py [--sitemap]

Çizgi adları, yerleri ve anlamları uygulamanın el falı sözlüğünden alınır
(fincan-atlasi app/supabase/functions/_shared/palm.ts), çekim adımları app/src/i18n/tr.ts'ten.
Sözlükte olmayan çizgi (evlilik, bilek) ya da ömür/yaş hesabı yazılmaz.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import semboller as S  # noqa: E402

E = S.E
YOL = "/rehber/el-fali-nasil-bakilir/"

CIZGILER = [
    ("Kalp çizgisi", "Parmakların hemen altında, serçe parmak tarafından işaret parmağına doğru uzanan üst çizgi.",
     "El falında duyguların, sevginin ve yakın bağların çizgisi sayılır."),
    ("Akıl çizgisi", "Kalp çizgisinin altında, başparmak tarafından avucu boydan boya geçen çizgi.",
     "Gelenekte düşünme biçimini, merakı ve karar verişi anlatır."),
    ("Hayat çizgisi", "Başparmağın dibini bir yay gibi saran, bileğe doğru inen çizgi.",
     "El falında yaşama sevincini, enerjiyi ve hayatın akışını simgeler; ömrün uzunluğunu söylemez."),
    ("Kader çizgisi", "Avucun ortasından orta parmağa doğru yükselen dikey çizgi; çoğu elde silik ya da yoktur.",
     "Gelenekte yol seçimlerini, hedefleri ve insanın kendi yönünü çizmesini anlatır."),
]

ADIMLAR = [
    ("El falını seç", "Uygulamada El falı’nı seç: tek fotoğraf, avuç içi."),
    ("Avucunu aç", "Yazı yazdığın elinin avucunu tamamen aç, parmaklarını hafifçe ayır."),
    ("Üstten çek", "Aydınlık bir yerde telefonu elinin tam üstünde tut; parmak uçları ve bilek kadrajda görünsün."),
    ("Çizgilerini işaretli gör", "Fotoğrafta seçilebilen çizgiler avucunun üzerinde işaretlenir. Silik kalan çizgi işaretlenmeyebilir."),
    ("Yorumunu oku", "Yorum kalp, akıl, hayat ve kader çizgilerini ve elinin biçimini ayrı bölümlerde anlatır."),
]


def sayfa() -> str:
    url = f"{S.SITE}{YOL}"
    title = "El Falı Nasıl Bakılır? Çizgiler ve Anlamları · Fincan Atlası"
    h1 = "El falı nasıl bakılır? Çizgiler ve anlamları"
    desc = ("El falında kalp, akıl, hayat ve kader çizgisi avucun neresindedir, gelenekte ne anlatır? "
            "Hangi elin çekileceği ve iyi fotoğraf için kısa rehber. Eğlence amaçlıdır.")
    ld_article = {
        "@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc,
        "inLanguage": "tr", "mainEntityOfPage": url, "image": f"{S.SITE}/assets/og_image.png",
        "datePublished": S.yayin_tarihi(S.KOK / YOL.strip("/") / "index.html"), "dateModified": S.BUGUN,
        "author": {"@type": "Organization", "name": "Fincan Atlası", "url": f"{S.SITE}/"},
        "publisher": {"@type": "Organization", "name": "Fincan Atlası",
                      "logo": {"@type": "ImageObject", "url": f"{S.SITE}/assets/app_icon.png"}},
    }
    ld_crumb = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Fincan Atlası", "item": f"{S.SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "El falı nasıl bakılır?", "item": url},
        ],
    }
    cizgiler = "\n".join(
        f"    <h3>{E(ad)}</h3>\n    <p><strong>Nerede?</strong> {E(yer)}</p>\n    <p><strong>Ne anlatır?</strong> {E(anlam)}</p>"
        for ad, yer, anlam in CIZGILER)
    adimlar = "\n".join(f"      <li><strong>{E(b)}.</strong> {E(m)}</li>" for b, m in ADIMLAR)
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{E(h1)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{S.SITE}/assets/og_image.png">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="tr_TR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="stylesheet" href="/assets/rehber.css">
<script type="application/ld+json">{json.dumps(ld_article, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld_crumb, ensure_ascii=False)}</script>
</head>
<body>
<header class="top">
  <a class="brand" href="/"><img src="/assets/app_icon.png" alt="" width="32" height="32">Fincan Atlası</a>
</header>

<main>
  <nav class="crumbs" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> › <span>El falı nasıl bakılır?</span></nav>

  <h1>{E(h1)}</h1>

  <p class="answer"><strong>Kısa cevap:</strong> El falında avuç içindeki dört ana çizgiye bakılır: kalp, akıl, hayat ve kader çizgisi. Her birinin yeri ayrıdır ve gelenekte farklı bir konuyu anlatır.</p>
  <p class="meta-line">Çizgilerin yeri ve anlamı Fincan Atlası’nın el falı sözlüğünden alınmıştır.</p>

  <section>
    <h2>Dört ana çizgi ve anlamları</h2>
{cizgiler}
  </section>

  <section>
    <h2>El falı hangi elden bakılır?</h2>
    <p>Fincan Atlası’nda yazı yazdığın elinin avuç içi çekilir.</p>
  </section>

  <section class="how">
    <h2>Uygulamada adım adım</h2>
    <ol>
{adimlar}
    </ol>
    <a class="btn-primary" data-store href="{S.PLAY}">Avucuna uygulamada bak</a>
    <div class="stores">
      <a class="store" href="{S.APP_STORE}"><span class="ficon mz ios" aria-hidden="true"></span><span><small>iPhone için</small>App Store</span></a>
      <a class="store" href="{S.PLAY}"><span class="ficon mz play" aria-hidden="true"></span><span><small>Android için</small>Google Play</span></a>
    </div>
  </section>

  <section>
    <h2>Kahve falını da merak ediyorsan</h2>
    <div class="cards">
{S.kart("/rehber/kahve-fali-nasil-bakilir/", "telefon", "Kahve falı nasıl bakılır?", "Fincanı fotoğraflamaktan yorumu okumaya adım adım")}
{S.kart("/semboller/", "liste", "Kahve falı sembolleri", "Sembollerin telvedeki şekli ve anlamı")}
    </div>
  </section>

  <aside class="fun">
    <strong>Eğlence için</strong>
    <p>Fincan Atlası eğlence ve kişisel düşünme amaçlıdır. Sağlık, hukuk, finans veya güvenlik kararlarının yerine geçmez.</p>
  </aside>
</main>

<footer>
  <a href="/semboller/">Kahve falı sembolleri</a> · <a href="/rehber/kahve-fali-nasil-bakilir/">Kahve falı nasıl bakılır?</a>
  <br><a href="/gizlilik/">Gizlilik Politikası</a> · <a href="/kosullar/">Kullanım Koşulları</a> · <a href="/hesap-silme/">Hesap silme</a>
  <br>&copy; 2026 Fincan Atlası
</footer>
<script>
  (function () {{
    var ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    if (ios) document.querySelectorAll('[data-store]').forEach(function (a) {{ a.href = '{S.APP_STORE}'; }});
  }})();
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sitemap", action="store_true")
    a = ap.parse_args()
    hedef = S.KOK / YOL.strip("/") / "index.html"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text(sayfa(), encoding="utf-8")
    print("yazıldı:", hedef.relative_to(S.KOK))
    if a.sitemap:
        S.sitemap_guncelle([YOL])


if __name__ == "__main__":
    main()
