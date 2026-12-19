#!/usr/bin/env python3
"""Sembol sayfalarını data/semboller.json'dan üretir.

Kullanım (depo kökünden):
    python3 scripts/semboller.py            # tüm semboller + /semboller/ merkez sayfası + sitemap
    python3 scripts/semboller.py --only kus # yalnız bir sembol sayfası (önizleme)

Anlamlar uygulamanın sembol sözlüğünden gelir (data/semboller.json → "kaynak").
Sözlükte olmayan anlam bu betiğe yazılmaz.
"""
from __future__ import annotations

import argparse
import html
import json
import re
from datetime import date
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
SITE = "https://fincan.koseogluapps.com"
PLAY = "https://play.google.com/store/apps/details?id=app.fincanatlasi"
APP_STORE = "https://apps.apple.com/tr/app/id6816379260"
BUGUN = date.today().isoformat()
# Uygulama: günlük ücretsiz analiz telefonu doğrulanmış hesapta açılır (app/src/i18n/tr.ts).
# Sembol isteği uç noktası ("fıncan mac" oturumunun Supabase fonksiyonu). Boşsa form gönderemez.
ISTEK_UC = "https://vaicgzopgxwyfrupwhnc.supabase.co/functions/v1/symbol-request"
ISTEK_ANAHTAR = ""  # verify_jwt=false: anahtar gönderilmez
UCRETSIZ_NOT = "Telefonunu doğrulayan hesaplarda her gün 1 ücretsiz analiz."

E = html.escape

IKON = {
    # Lucide tarzı çizgi simgeler (24x24, stroke)
    "kus": '<path d="M16 7h.01"/><path d="M3.4 18H12a8 8 0 0 0 8-8V7a4 4 0 0 0-7.28-2.3L2 20"/><path d="m20 7 2 .5-2 .5"/><path d="M10 18v3"/><path d="M14 17.75V21"/><path d="M7 18a6 6 0 0 0 3.84-10.61"/>',
    "yol": '<path d="M4 19 8 5"/><path d="m16 5 4 14"/><path d="M12 6v2"/><path d="M12 11v2"/><path d="M12 16v2"/>',
    "kalp": '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/>',
    "anahtar": '<circle cx="7.5" cy="15.5" r="5.5"/><path d="m21 2-9.6 9.6"/><path d="m15.5 7.5 3 3L22 7l-3-3"/>',
    "kopru": '<path d="M2 18h20"/><path d="M2 18c3-6 7-8 10-8s7 2 10 8"/><path d="M7 18v-4"/><path d="M12 18v-8"/><path d="M17 18v-4"/>',
    "yildiz": '<path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>',
    "agac": '<path d="M12 22v-7"/><path d="M9 15h6"/><path d="M12 2 6 10h3l-4 5h14l-4-5h3Z"/>',
    "balik": '<path d="M6.5 12c.94-3.46 4.94-6 8.5-6 3.56 0 6.06 2.54 7 6-.94 3.47-3.44 6-7 6s-7.56-2.53-8.5-6Z"/><path d="M18 12v.5"/><path d="M7 10.67C7 8 5.58 5.97 2.73 5.5c-1 1.5-1 5 .23 6.5-1.24 1.5-1.24 5-.23 6.5C5.58 18.03 7 16 7 13.33"/>',
    "dag": '<path d="m8 3 4 8 5-5 5 15H2L8 3z"/>',
    "hilal": '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    "halka": '<circle cx="12" cy="12" r="8"/>',
    "cicek": '<circle cx="12" cy="12" r="3"/><path d="M12 9V3"/><path d="M12 21v-6"/><path d="M9 12H3"/><path d="M21 12h-6"/><path d="m9.9 9.9-4.2-4.2"/><path d="m18.3 18.3-4.2-4.2"/><path d="m14.1 9.9 4.2-4.2"/><path d="m5.7 18.3 4.2-4.2"/>',
    "kedi": '<path d="M12 5c.67 0 1.35.09 2 .26 1.78-2 5.03-2.84 6.42-2.26 1.4.58-.42 7-.42 7 .57 1.07 1 2.24 1 3.44C21 17.9 16.97 21 12 21s-9-3-9-7.56c0-1.25.5-2.4 1-3.44 0 0-1.89-6.42-.5-7 1.39-.58 4.72.23 6.5 2.23A9.04 9.04 0 0 1 12 5Z"/><path d="M8 14v.5"/><path d="M16 14v.5"/><path d="M11.25 16.25h1.5L12 17l-.75-.75Z"/>',
    "kopek": '<path d="M11.25 16.25h1.5L12 17z"/><path d="M16 14v.5"/><path d="M4.42 11.247A13.152 13.152 0 0 0 4 14.556C4 18.728 7.582 21 12 21s8-2.272 8-6.444a11.702 11.702 0 0 0-.493-3.309"/><path d="M8 14v.5"/><path d="M8.5 8.5c-.384 1.05-1.083 2.028-2.344 2.5-1.931.722-3.576-.297-3.656-1-.113-.994 1.177-6.53 4-7 1.923-.321 3.651.845 3.651 2.235A7.497 7.497 0 0 1 14 5.277c0-1.39 1.844-2.598 3.767-2.277 2.823.47 4.113 6.006 4 7-.08.703-1.725 1.722-3.656 1-1.261-.472-1.855-1.45-2.239-2.5"/>',
    "at": '<path d="M5 21v-6l2-3h7l2-5 2-2 3 2-1 2h-2l-1 4v8"/><path d="M9 12v9"/><path d="M14 12v9"/><path d="M5 15 3 18"/>',
    "yilan": '<path d="M3 18c2.5 0 2.5-4 5-4s2.5 4 5 4 2.5-6 5-6 2-3 2-5"/><circle cx="19.5" cy="5.5" r="2"/>',
    "deve": '<path d="M4 21v-7c0-2 1-3 2.5-3 1-3 2-4.5 3.5-4.5S12 8 13 11c.7-1.5 1.5-2 2.5-2s1.8 1.2 2 3h1.5l1.5-3 1.5 1-2 5v6"/><path d="M8 14v7"/><path d="M15 14v7"/>',
    "goz": '<path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/>',
    "liste": '<path d="M2 4.5A2.5 2.5 0 0 1 4.5 2H12v18H4.5A2.5 2.5 0 0 0 2 22.5v-18Z"/><path d="M22 4.5A2.5 2.5 0 0 0 19.5 2H12v18h7.5a2.5 2.5 0 0 1 2.5 2.5v-18Z"/>',
    "telefon": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M12 18h.01"/>',
}


def svg(ad: str) -> str:
    return (
        '<svg viewBox="0 0 24 24" fill="none" stroke-width="1.8" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-hidden="true">{IKON[ad]}</svg>'
    )


def kucuk(ad: str) -> str:
    """Türkçe ilk harfi küçült (İ→i, I→ı)."""
    ilk = {"İ": "i", "I": "ı"}.get(ad[0], ad[0].lower())
    return ilk + ad[1:]


def veri() -> dict:
    return json.loads((KOK / "data" / "semboller.json").read_text(encoding="utf-8"))


def ilgili(s: dict, tum: list[dict], adet: int = 5) -> list[dict]:
    ayni = [x for x in tum if x["bolum"] == s["bolum"] and x["slug"] != s["slug"]]
    diger = [x for x in tum if x["bolum"] != s["bolum"]]
    return (ayni + diger)[:adet]


def kart(href: str, ikon: str, baslik: str, metin: str) -> str:
    return (
        f'<a class="link-card" href="{E(href)}"><span class="ficon">{svg(ikon)}</span>'
        f'<span><strong>{E(baslik)}</strong><small>{E(metin)}</small></span></a>'
    )


def sayfa(s: dict, d: dict) -> str:
    bolumler = d["bolumler"]
    bolum = bolumler[s["bolum"]]
    ad = s["ad"]
    adk = kucuk(ad)
    url = f"{SITE}/semboller/{s['slug']}/"
    title = f"Kahve Falında {ad} Görmek Ne Anlama Gelir? · Fincan Atlası"
    h1 = f"Kahve falında {adk} görmek ne anlama gelir?"
    anlam_kucuk = s["anlam"][0].lower() + s["anlam"][1:]
    desc = f"Telvede {adk}: {anlam_kucuk} Fincanda nasıl görünür, yorumda hangi bölümde yer alır?"
    if len(desc) > 160:
        desc = f"Telvede {adk} ne anlama gelir, fincanda nasıl görünür ve yorumda hangi bölümde yer alır? Fincan Atlası sembol sözlüğü."
    bolum_listesi = ", ".join(bolumler.values())

    ld_article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": h1[:110],
        "description": desc,
        "inLanguage": "tr",
        "mainEntityOfPage": url,
        "image": f"{SITE}/assets/og_image.png",
        "datePublished": BUGUN,
        "dateModified": BUGUN,
        "author": {"@type": "Organization", "name": "Fincan Atlası", "url": f"{SITE}/"},
        "publisher": {
            "@type": "Organization",
            "name": "Fincan Atlası",
            "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/app_icon.png"},
        },
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Fincan Atlası", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Semboller", "item": f"{SITE}/semboller/"},
            {"@type": "ListItem", "position": 3, "name": ad, "item": url},
        ],
    }

    canli = s.get("uygulamada_canli", True)
    # Sözlüğe yeni eklenen sembol uygulamada henüz canlı değilse tanıma/işaretleme iddiası yazılmaz.
    isaret = " Fincan Atlası bu biçime benzeyen bölgeyi fotoğrafın üzerinde işaretler ve ne kadar belirgin olduğunu gösterir." if canli else ""
    how_baslik = f"Fincanında {E(adk)} var mı?" if canli else "Fincanını uygulamada analiz et"

    kartlar = "\n".join(
        kart(f"/semboller/{x['slug']}/", x["slug"], x["ad"], bolumler[x["bolum"]]) for x in ilgili(s, d["semboller"])
    )
    kartlar += "\n" + kart("/semboller/", "liste", "Tüm semboller", f"{len(d['semboller'])} sembol ve anlamları")

    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{E(h1[0].upper() + h1[1:])}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{SITE}/assets/og_image.png">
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
  <nav class="crumbs" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> › <a href="/semboller/">Semboller</a> › <span>{E(ad)}</span></nav>

  <h1><span class="glyph" aria-hidden="true">{svg(s['slug'])}</span>{E(h1[0].upper() + h1[1:])}</h1>

  <p class="answer"><strong>Kısa cevap:</strong> {E(s['anlam'])}</p>
  <p class="meta-line">Bölüm: <strong>{E(bolum)}</strong> · Kaynak: Fincan Atlası sembol sözlüğü</p>

  <section>
    <h2>Fincanda nasıl görünür?</h2>
    <p>{E(s['gorunum'])}.{isaret}</p>
  </section>

  <section>
    <h2>Yorumda nerede yer alır?</h2>
    <p>{E(ad)}, yorumunda <strong>{E(bolum)}</strong> başlığı altında anlatılır. Fincan Atlası yorumu beş bölümden oluşur: {E(bolum_listesi)}.</p>
  </section>

  <section class="how">
    <h2>{how_baslik}</h2>
    <div class="how-grid">
      <ol>
        <li><strong>Fotoğrafları çek.</strong> Fincanın içi üç açıdan, tabağı bir kez. Fotoğraf net değilse uygulama hemen söyler.</li>
        <li><strong>Sembolleri işaretli gör.</strong> Telvede bulunan her sembolün yeri fotoğrafta gösterilir.</li>
        <li><strong>Anlamını oku.</strong> Her sembolün ne anlama geldiğini uygulamada okursun.</li>
      </ol>
      <img src="/assets/shot_symbol.jpg" alt="Fincan Atlası sembol ayrıntısı ekranı" width="220" loading="lazy">
    </div>
    <a class="btn-primary" data-store href="{PLAY}">Fincanını uygulamada analiz et</a>
    <div class="stores">
      <a class="store" href="{APP_STORE}"><span class="ficon mz ios" aria-hidden="true"></span><span><small>iPhone için</small>App Store</span></a>
      <a class="store" href="{PLAY}"><span class="ficon mz play" aria-hidden="true"></span><span><small>Android için</small>Google Play</span></a>
    </div>
    <p class="note">{E(UCRETSIZ_NOT)}</p>
  </section>

  <section>
    <h2>İlgili semboller</h2>
    <div class="cards">
{kartlar}
    </div>
  </section>

  <aside class="fun">
    <strong>Eğlence için</strong>
    <p>Fincan Atlası eğlence ve kişisel düşünme amaçlıdır. Sağlık, hukuk, finans veya güvenlik kararlarının yerine geçmez.</p>
  </aside>
</main>

<footer>
  <a href="/gizlilik/">Gizlilik Politikası</a> · <a href="/kosullar/">Kullanım Koşulları</a> · <a href="/hesap-silme/">Hesap silme</a>
  <br>&copy; 2026 Fincan Atlası
</footer>
<script>
  // Ana düğme: iPhone/iPad'de App Store, diğerlerinde Google Play.
  (function () {{
    var ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    if (ios) document.querySelectorAll('[data-store]').forEach(function (a) {{ a.href = '{APP_STORE}'; }});
  }})();
</script>
</body>
</html>
"""


def merkez(d: dict) -> str:
    bolumler = d["bolumler"]
    url = f"{SITE}/semboller/"
    n = len(d["semboller"])
    title = "Kahve Falı Sembolleri ve Anlamları · Fincan Atlası"
    desc = f"Telvede görülen {n} sembol ve anlamları: kuş, yol, kalp, balık, ağaç ve daha fazlası. Fincan Atlası sembol sözlüğü, eğlence amaçlı."
    gruplar = []
    for anahtar, bolum in bolumler.items():
        uyeler = [s for s in d["semboller"] if s["bolum"] == anahtar]
        if not uyeler:
            continue
        kartlar = "\n".join(kart(f"/semboller/{s['slug']}/", s["slug"], s["ad"], s["anlam"]) for s in uyeler)
        gruplar.append(f'  <section data-grup>\n    <h2>{E(bolum)}</h2>\n    <div class="cards cards-wide">\n{kartlar}\n    </div>\n  </section>')
    ld_list = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Kahve falı sembolleri",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": s["ad"], "url": f"{SITE}/semboller/{s['slug']}/"}
            for i, s in enumerate(d["semboller"])
        ],
    }
    ld_crumb = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Fincan Atlası", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Semboller", "item": url},
        ],
    }
    grup_html = "\n".join(gruplar)
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="Kahve falı sembolleri ve anlamları">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="{SITE}/assets/og_image.png">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="tr_TR">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="/assets/favicon.png">
<link rel="stylesheet" href="/assets/rehber.css">
<script type="application/ld+json">{json.dumps(ld_list, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld_crumb, ensure_ascii=False)}</script>
</head>
<body>
<header class="top">
  <a class="brand" href="/"><img src="/assets/app_icon.png" alt="" width="32" height="32">Fincan Atlası</a>
</header>

<main>
  <nav class="crumbs" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> › <span>Semboller</span></nav>

  <h1><span class="glyph" aria-hidden="true">{svg('liste')}</span>Kahve falı sembolleri ve anlamları</h1>
  <p class="lede">Fincan Atlası sembol sözlüğündeki {n} sembol, yorumdaki bölümlerine göre. Her birinin fincanda nasıl göründüğünü ve ne anlama gelebileceğini sembolün sayfasında bulursun.</p>

  <div class="ara" role="search">
    <label for="sembol-ara">Sembol ara</label>
    <input id="sembol-ara" type="search" placeholder="Örn. kuş, yılan, anahtar" autocomplete="off" enterkeyhint="search">
  </div>

  <div id="ara-yok" class="ara-yok" hidden>
    <p><strong>“<span id="ara-sorgu"></span>” sözlükte yok.</strong> Aradığın sembolü bize bildir; inceleyip sözlüğe eklemeye çalışalım.</p>
    <form id="istek-form" data-uc="{E(ISTEK_UC)}" data-anahtar="{E(ISTEK_ANAHTAR)}" novalidate>
      <label for="istek-sembol">Sembolün adı</label>
      <div class="istek-satir">
        <input id="istek-sembol" name="sembol" type="text" maxlength="40" autocomplete="off" required>
        <button type="submit" class="btn-ikincil">Bize bildir</button>
      </div>
      <input name="hp" type="text" tabindex="-1" autocomplete="off" aria-hidden="true" class="hp">
      <p id="istek-durum" class="istek-durum" role="status" aria-live="polite"></p>
      <p class="istek-not">Yalnız yazdığın sembol adı gönderilir; ad, e-posta ya da başka kişisel bilgi istemiyoruz.</p>
    </form>
  </div>

{grup_html}

  <section>
    <h2>Nasıl bakılır?</h2>
    <div class="cards cards-wide">
{kart("/rehber/kahve-fali-nasil-bakilir/", "telefon", "Kahve falı nasıl bakılır?", "Fincanı fotoğraflamaktan yorumu okumaya adım adım")}
    </div>
  </section>

  <section class="how">
    <h2>Fincanında hangi semboller var?</h2>
    <p>Fincanının fotoğrafını çek; uygulama telvedeki sembolleri fotoğrafın üzerinde işaretlesin, anlamlarını oku.</p>
    <a class="btn-primary" data-store href="{PLAY}">Fincanını uygulamada analiz et</a>
    <div class="stores">
      <a class="store" href="{APP_STORE}"><span class="ficon mz ios" aria-hidden="true"></span><span><small>iPhone için</small>App Store</span></a>
      <a class="store" href="{PLAY}"><span class="ficon mz play" aria-hidden="true"></span><span><small>Android için</small>Google Play</span></a>
    </div>
    <p class="note">{E(UCRETSIZ_NOT)}</p>
  </section>

  <aside class="fun">
    <strong>Eğlence için</strong>
    <p>Fincan Atlası eğlence ve kişisel düşünme amaçlıdır. Sağlık, hukuk, finans veya güvenlik kararlarının yerine geçmez.</p>
  </aside>
</main>

<footer>
  <a href="/gizlilik/">Gizlilik Politikası</a> · <a href="/kosullar/">Kullanım Koşulları</a> · <a href="/hesap-silme/">Hesap silme</a>
  <br>&copy; 2026 Fincan Atlası
</footer>
<script>
  (function () {{
    var ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
    if (ios) document.querySelectorAll('[data-store]').forEach(function (a) {{ a.href = '{APP_STORE}'; }});
  }})();
</script>
<script src="/assets/sembol-ara.js" defer></script>
</body>
</html>
"""


def sitemap_guncelle(yollar: list[str]) -> None:
    p = KOK / "sitemap.xml"
    t = p.read_text(encoding="utf-8")
    for yol in yollar:
        loc = f"{SITE}{yol}"
        satir = f"  <url><loc>{loc}</loc><lastmod>{BUGUN}</lastmod></url>\n"
        if f"<loc>{loc}</loc>" in t:
            t = re.sub(rf"  <url><loc>{re.escape(loc)}</loc><lastmod>[^<]*</lastmod></url>\n", satir, t)
        else:
            t = t.replace("</urlset>", satir + "</urlset>")
    p.write_text(t, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="yalnız bu slug")
    ap.add_argument("--sitemap", action="store_true", help="sitemap.xml'e ekle")
    a = ap.parse_args()
    d = veri()
    secili = [s for s in d["semboller"] if not a.only or s["slug"] == a.only]
    if not secili:
        raise SystemExit(f"slug yok: {a.only}")
    yollar = []
    for s in secili:
        hedef = KOK / "semboller" / s["slug"] / "index.html"
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_text(sayfa(s, d), encoding="utf-8")
        yollar.append(f"/semboller/{s['slug']}/")
        print("yazıldı:", hedef.relative_to(KOK))
    if not a.only:
        hedef = KOK / "semboller" / "index.html"
        hedef.write_text(merkez(d), encoding="utf-8")
        yollar.insert(0, "/semboller/")
        print("yazıldı:", hedef.relative_to(KOK))
    if a.sitemap:
        sitemap_guncelle(yollar)
        print("sitemap güncellendi:", len(yollar))


if __name__ == "__main__":
    main()
