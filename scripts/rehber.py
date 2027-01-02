#!/usr/bin/env python3
"""Rehber sayfası: /rehber/kahve-fali-nasil-bakilir/

Kullanım (depo kökünden):  python3 scripts/rehber.py [--sitemap]

Metin uygulamanın kendi çekim rehberinden ve kalite uyarılarından gelir
(fincan-atlasi app/src/i18n/tr.ts → capture, quality). Geleneksel fal yöntemi anlatılmaz.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import semboller as S  # noqa: E402

E = S.E
YOL = "/rehber/kahve-fali-nasil-bakilir/"

ADIMLAR = [
    ("Kahve falını seç", "Uygulamada “Bugün neye bakalım?” ekranında Kahve falı’nı seç: dört fotoğraf, fincan ve tabak."),
    ("Fincanın içini üstten çek", "Telefonu fincanın tam üstünde, fincana paralel tut."),
    ("Sol açıdan çek", "Fincanı hafifçe sağa çevir; sol iç duvar görünsün."),
    ("Sağ açıdan çek", "Fincanı hafifçe sola çevir; sağ iç duvar görünsün."),
    ("Tabağı çek", "Bu adımda fincanı değil tabağı çekiyorsun: fincanı kaldır, tabağın üstten tamamı kadrajda görünsün."),
    ("Kalite kontrolünü bekle", "Uygulama her fotoğrafı kontrol eder. Fotoğraf net değilse hemen söyler; yeniden çekersin, hakkın gitmez."),
    ("Sembolleri işaretli gör", "Telvede bulunan her sembolün yeri fotoğrafta işaretlenir; ne kadar belirgin olduğu güven seviyesiyle gösterilir."),
    ("Yorumunu oku", "Yorum beş bölümden oluşur: {bolumler}. İstersen seçtiğin bölümleri WhatsApp’ta paylaşabilirsin."),
]

IPUCLARI = [
    "Gün ışığında ya da aydınlık bir yerde çek.",
    "Fincan kenarının tamamı kadrajda görünsün.",
    "Telefonu sabit ve fincana paralel tut.",
    "Flaş parlaması telveyi silebilir; mümkünse flaşsız çek.",
    "Aydınlık ve sade bir zemin en iyisi.",
]

UYARILAR = [
    ("Bulanık", "Telefonu sabit tut ve odaklanması için ekrana dokun."),
    ("Çok karanlık", "Daha aydınlık bir yere geç ya da ışığı aç."),
    ("Çok parlak", "Doğrudan güneş ya da lamba altından çık; yumuşak ışıkta çek."),
    ("Flaş yansıması", "Flaşı kapat; ışığı yandan alarak çek, telvedeki parlama kaybolsun."),
    ("Fincan kenarı görünmüyor", "Biraz uzaklaş; fincanın tüm kenarı kadrajda olsun."),
    ("Fincan çok uzakta", "Yaklaş; fincanın ağzı kadrajın büyük kısmını doldursun."),
    ("Tabak bulunamadı", "Fincanı kaldır; tabağın üstten tamamı kadrajda görünsün."),
    ("Çözünürlük düşük", "Kamerayla tam çözünürlükte çek; ekran görüntüsü ya da küçültülmüş fotoğraf kullanma."),
]


def sayfa(d: dict) -> str:
    url = f"{S.SITE}{YOL}"
    bolumler = ", ".join(d["bolumler"].values())
    title = "Kahve Falı Nasıl Bakılır? Fotoğrafla Adım Adım · Fincan Atlası"
    h1 = "Kahve falı nasıl bakılır? Fotoğrafla adım adım"
    desc = "Fincan Atlası ile kahve falı: fincanın içini üç açıdan, tabağı bir kez çek; telvedeki sembolleri işaretli gör ve yorumunu oku. İyi fotoğraf için ipuçları."
    ld_article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": h1,
        "description": desc,
        "inLanguage": "tr",
        "mainEntityOfPage": url,
        "image": f"{S.SITE}/assets/og_image.png",
        "datePublished": S.yayin_tarihi(S.KOK / YOL.strip("/") / "index.html"),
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
            {"@type": "ListItem", "position": 2, "name": "Kahve falı nasıl bakılır?", "item": url},
        ],
    }
    adimlar = "\n".join(
        f"        <li><strong>{E(b)}.</strong> {E(m.format(bolumler=bolumler))}</li>" for b, m in ADIMLAR
    )
    ipuclari = "\n".join(f"      <li>{E(x)}</li>" for x in IPUCLARI)
    uyarilar = "\n".join(f"      <tr><th scope=\"row\">{E(a)}</th><td>{E(b)}</td></tr>" for a, b in UYARILAR)
    kartlar = "\n".join(
        S.kart(f"/semboller/{s['slug']}/", s["slug"], s["ad"], d["bolumler"][s["bolum"]]) for s in d["semboller"]
    )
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
  <nav class="crumbs" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> › <span>Kahve falı nasıl bakılır?</span></nav>

  <h1><span class="glyph" aria-hidden="true">{S.svg('liste')}</span>{E(h1)}</h1>

  <p class="answer"><strong>Kısa cevap:</strong> Fincan Atlası’nda fincanının içini üç açıdan, tabağını bir kez fotoğraflarsın; uygulama telvedeki sembolleri fotoğrafın üzerinde işaretler ve her birinin anlamını yorumunda anlatır.</p>
  <p class="meta-line">Bu sayfa Fincan Atlası uygulamasının yöntemini anlatır.</p>

  <section class="how">
    <h2>Adım adım</h2>
    <div class="how-grid">
      <ol>
{adimlar}
      </ol>
      <img src="/assets/shot_guide.jpg" alt="Fincan Atlası çekim rehberi ekranı" width="220" loading="lazy">
    </div>
    <a class="btn-primary" data-store href="{S.PLAY}">Fincanını uygulamada analiz et</a>
    <div class="stores">
      <a class="store" href="{S.APP_STORE}"><span class="ficon mz ios" aria-hidden="true"></span><span><small>iPhone için</small>App Store</span></a>
      <a class="store" href="{S.PLAY}"><span class="ficon mz play" aria-hidden="true"></span><span><small>Android için</small>Google Play</span></a>
    </div>
    <p class="note">{E(S.UCRETSIZ_NOT)}</p>
  </section>

  <section>
    <h2>İyi bir fincan fotoğrafı için</h2>
    <ul>
{ipuclari}
    </ul>
  </section>

  <section>
    <h2>Uygulama bir uyarı verirse</h2>
    <table class="tips">
      <thead><tr><th scope="col">Uyarı</th><th scope="col">Ne yapmalı?</th></tr></thead>
      <tbody>
{uyarilar}
      </tbody>
    </table>
  </section>

  <section>
    <h2>Kahve falı sembolleri</h2>
    <p>Sembol listesinde {S.toplam(d)} sembolün fincanda nasıl göründüğünü ve ne anlama gelebileceğini bulursun.</p>
    <div class="cards">
{kartlar}
    </div>
  </section>

  <section>
    <h2>Diğer rehberler</h2>
    <div class="cards">
{S.kart(S.KAPATMA_YOLU, "fincan", "Fincan nasıl kapatılır?", "Bekleme süresi ve fincanın tabağa yapışması")}
{S.kart(S.YAPAY_ZEKA_YOLU, "telefon", "Yapay zekâ ile kahve falı", "Neyi arar, ne kadar emin olur, nerede yanılır")}
{S.kart("/rehber/el-fali-nasil-bakilir/", "telefon", "El falı nasıl bakılır?", "Dört ana çizgi, yerleri ve anlamları")}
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
    d = S.veri()
    hedef = S.KOK / YOL.strip("/") / "index.html"
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text(sayfa(d), encoding="utf-8")
    print("yazıldı:", hedef.relative_to(S.KOK))
    if a.sitemap:
        S.sitemap_guncelle([YOL])
        print("sitemap güncellendi")


if __name__ == "__main__":
    main()
