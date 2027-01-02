#!/usr/bin/env python3
"""Hayvan sembolleri toplu sayfası: /semboller/hayvanlar/

Kullanım (depo kökünden):  python3 scripts/hayvanlar.py [--sitemap]

Görünüm ve anlamlar data/semboller.json'dan (uygulamanın sembol sözlüğü) gelir; burada yeni anlam yazılmaz.
Hayvanların çoğu yalnız uygulamanın Sembol rehberinde var, fincan analizinde yok (analizde: false); bu yüzden
sayfada uygulamanın bu hayvanları tanıdığı söylenmez.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import semboller as S  # noqa: E402

E = S.E
YOL = S.HAYVAN_YOLU
HEDEF = S.KOK / YOL.strip("/") / "index.html"


def sayfa(d: dict) -> str:
    url = f"{S.SITE}{YOL}"
    sozluk = {s["slug"]: s for s in d["semboller"]}
    hayvanlar = [sozluk[x] for x in S.HAYVANLAR]
    n = S.hayvan_sayisi(d)
    digerleri = [x for x in d["liste"] if x["tur"] == "hayvan"]
    adlar = [S.kucuk(s["ad"]) for s in hayvanlar]
    ad_listesi = ", ".join(adlar[:-1]) + " ve " + adlar[-1]
    title = "Kahve Falında Hayvan Sembolleri ve Anlamları · Fincan Atlası"
    h1 = "Kahve falında hayvan sembolleri ve anlamları"
    desc = f"Kahve falında hayvan görmek ne anlama gelir? Yılan, kedi, balık, aslan, fil ve {n - 5} hayvan daha: telvedeki şekli ve anlamı. Eğlence amaçlı."
    ld_article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": h1,
        "description": desc,
        "inLanguage": "tr",
        "mainEntityOfPage": url,
        "image": f"{S.SITE}/assets/og_image.png",
        "datePublished": S.yayin_tarihi(HEDEF),
        "dateModified": S.BUGUN,
        "author": {"@type": "Organization", "name": "Fincan Atlası", "url": f"{S.SITE}/"},
        "publisher": {"@type": "Organization", "name": "Fincan Atlası",
                      "logo": {"@type": "ImageObject", "url": f"{S.SITE}/assets/app_icon.png"}},
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Fincan Atlası", "item": f"{S.SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Semboller", "item": f"{S.SITE}/semboller/"},
            {"@type": "ListItem", "position": 3, "name": "Hayvan sembolleri", "item": url},
        ],
    }
    gorunumler = "\n".join(
        f'      <tr><th scope="row">{E(s["ad"])}</th><td>{E(s["gorunum"])}</td></tr>' for s in hayvanlar
    )
    anlamlar = "\n".join(S.kart(f"/semboller/{s['slug']}/", s["slug"], s["ad"], s["anlam"]) for s in hayvanlar)
    diger_tr = "\n".join(
        f'        <tr><th scope="row">{E(x["ad"])}</th><td>{E(x["anlam"])}</td><td>{E(x["gorunum"])}</td></tr>' for x in digerleri)
    bolum_satirlari = []
    for anahtar, bolum in d["bolumler"].items():
        uye = [s["ad"] if i == 0 else S.kucuk(s["ad"]) for i, s in enumerate(x for x in hayvanlar + digerleri if x["bolum"] == anahtar)]
        if uye:
            bolum_satirlari.append(f"      <li><strong>{E(bolum)}:</strong> {E(', '.join(uye))}</li>")
    bolumler = "\n".join(bolum_satirlari)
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
  <nav class="crumbs" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> › <a href="/semboller/">Semboller</a> › <span>Hayvan sembolleri</span></nav>

  <h1><span class="glyph" aria-hidden="true">{S.svg('at')}</span>{E(h1)}</h1>

  <p class="answer"><strong>Kısa cevap:</strong> Kahve falında her hayvanın yorumu farklıdır. Bu sayfada {n} hayvan var; en çok merak edilenler {E(ad_listesi)}. Aşağıda her birinin telvede nasıl göründüğünü ve ne anlama gelebileceğini yan yana bulursun.</p>
  <p class="meta-line">Kaynak: Fincan Atlası sembol sözlüğü ve sembol rehberi</p>

  <section>
    <h2>Hangi hayvan ne anlama gelir?</h2>
    <div class="cards cards-wide">
{anlamlar}
    </div>
  </section>

  <section>
    <h2>Telvede hangi hayvan nasıl görünür?</h2>
    <p>Fincandaki şekli bir hayvana benzettiysen kulak, boyun, kuyruk gibi ayrıntılara bak.</p>
    <table class="tips">
      <thead><tr><th scope="col">Hayvan</th><th scope="col">Telvedeki şekli</th></tr></thead>
      <tbody>
{gorunumler}
      </tbody>
    </table>
  </section>

  <section>
    <h2>Diğer hayvanlar: kartal, güvercin, baykuş ve daha fazlası</h2>
    <table class="tips">
      <thead><tr><th scope="col">Hayvan</th><th scope="col">Ne anlama gelebilir?</th><th scope="col">Telvedeki şekli</th></tr></thead>
      <tbody>
{diger_tr}
      </tbody>
    </table>
  </section>

  <section>
    <h2>Hangi hayvan hangi konuyla ilgilidir?</h2>
    <p>Her sembol bir konuya bağlıdır. Hayvanlar şöyle dağılır:</p>
    <ul>
{bolumler}
    </ul>
  </section>

  <section class="how">
    <h2>Fincanını uygulamada analiz et</h2>
    <p>Fincanının içini üç açıdan, tabağını bir kez fotoğrafla; telvede bulunan sembolleri fotoğrafın üzerinde gör ve yorumunu oku.</p>
    <a class="btn-primary" data-store href="{S.PLAY}">Fincanını uygulamada analiz et</a>
    <div class="stores">
      <a class="store" href="{S.APP_STORE}"><span class="ficon mz ios" aria-hidden="true"></span><span><small>iPhone için</small>App Store</span></a>
      <a class="store" href="{S.PLAY}"><span class="ficon mz play" aria-hidden="true"></span><span><small>Android için</small>Google Play</span></a>
    </div>
    <p class="note">{E(S.UCRETSIZ_NOT)}</p>
  </section>

  <section>
    <h2>Devamı</h2>
    <div class="cards">
{S.kart("/semboller/", "liste", "Tüm semboller", f"{S.toplam(d)} sembol ve anlamları")}
{S.kart("/rehber/kahve-fali-nasil-bakilir/", "telefon", "Kahve falı nasıl bakılır?", "Fotoğrafla adım adım")}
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
    S.yaz(HEDEF, sayfa(S.veri()))
    if a.sitemap:
        S.sitemap_guncelle([YOL])
        print("sitemap güncellendi")


if __name__ == "__main__":
    main()
