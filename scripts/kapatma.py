#!/usr/bin/env python3
"""Rehber sayfası: /rehber/kahve-fali-fincani-nasil-kapatilir/

Kullanım (depo kökünden):  python3 scripts/kapatma.py [--sitemap]

Geleneğe ait her bilgi KAYNAKLAR'daki yayımlanmış çalışmalardan okunup özetlenmiştir (okundu 2027-01-02).
Kaynakta olmayan bilgi (ör. kesin dakika) yazılmaz; inanışlar inanış olarak aktarılır, vaat yazılmaz.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import semboller as S  # noqa: E402

E = S.E
YOL = S.KAPATMA_YOLU
HEDEF = S.KOK / YOL.strip("/") / "index.html"

KAYNAKLAR = [
    ("Aslı Büyükokutan, “Muğla’daki Kahve Falına Bakma Geleneği Üzerine Bir Değerlendirme”, folklor/edebiyat, 18 (71), 2012, s. 104",
     "https://dergipark.org.tr/tr/download/article-file/255394"),
    ("Pelin Yılmaz, “Menengiçten Şuruba: Gaziantep’te İçecek Kültürü”, folklor/edebiyat, 18 (69), 2012, s. 29–30",
     "https://dergipark.org.tr/tr/download/article-file/255694"),
    ("İmran Gündüz Alptürker, “‘Fala İnanma Falsız Kalma’ Sözünün Gücüyle Dönüşen/Genişleyen Bağlam: ‘Kahve Falı’ Uygulamaları”, 2021",
     "https://dergipark.org.tr/en/download/article-file/1938742"),
]

ADIMLAR = [
    ("Telveyi kararında bırak", "Kahveni iç; dipte kalan telve ne çok sulu ne de kupkuru olsun."),
    ("Tabağı fincanın üstüne kapat", "İstersen bu sırada bir dilek tut. Gelenekte her fincanda tek dilek tutulur."),
    ("Hafifçe çalkala", "Fincanı birkaç kez hafifçe döndür; Muğla’da bu üç kez yapılır."),
    ("Ters çevir", "Fincanla tabağı birlikte ters çevir. Bu sırada “Neyse halim, çıksın falım” denir."),
    ("Soğumasını bekle", "Fincanın dibi ve tabak soğumadan açılmaz."),
    ("Fincanı tabaktan ayır", "Önce fincana, sonra tabağa bakılır."),
]


def sayfa() -> str:
    url = f"{S.SITE}{YOL}"
    title = "Kahve Falı Fincanı Nasıl Kapatılır? Tabağa Yapışırsa · Fincan Atlası"
    h1 = "Kahve falı fincanı nasıl kapatılır, tabağa yapışırsa ne demek?"
    desc = ("Kahve falı için fincan nasıl kapatılır, ne kadar bekletilir, tabağa yapışması gelenekte ne sayılır? "
            "Halk kültürü araştırmalarından kısa rehber.")
    ld_article = {
        "@context": "https://schema.org", "@type": "Article", "headline": h1, "description": desc,
        "inLanguage": "tr", "mainEntityOfPage": url, "image": f"{S.SITE}/assets/og_image.png",
        "datePublished": S.yayin_tarihi(HEDEF), "dateModified": S.BUGUN,
        "author": {"@type": "Organization", "name": "Fincan Atlası", "url": f"{S.SITE}/"},
        "publisher": {"@type": "Organization", "name": "Fincan Atlası",
                      "logo": {"@type": "ImageObject", "url": f"{S.SITE}/assets/app_icon.png"}},
        "citation": [u for _, u in KAYNAKLAR],
    }
    ld_crumb = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Fincan Atlası", "item": f"{S.SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Fincan nasıl kapatılır?", "item": url},
        ],
    }
    kaynaklar = "\n".join(f'      <li><a href="{E(u)}" rel="noopener">{E(ad)}</a></li>' for ad, u in KAYNAKLAR)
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
  <nav class="crumbs" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> › <span>Fincan nasıl kapatılır?</span></nav>

  <h1>{E(h1)}</h1>

  <p class="answer"><strong>Kısa cevap:</strong> Kahve bitince tabak fincanın üstüne kapatılır, fincan hafifçe çalkalanır ve ikisi birlikte ters çevrilir. Dibi soğuyana kadar beklenir. Soğuduğu halde tabaktan ayrılmayan fincan, halk inancında dileklerin kabul olacağına yorulur.</p>
  <p class="meta-line">Bu sayfa kahve falı geleneğini inceleyen yayımlanmış araştırmalara dayanır; kaynaklar sayfanın sonunda.</p>

  <section>
    <h2>Fincan adım adım nasıl kapatılır?</h2>
    <ol>
{adimlar}
    </ol>
    <p>Ayrıntılar kaynaktan kaynağa değişir; burada ortak adımları topladık.</p>
  </section>

  <section>
    <h2>Fincan kaç dakika bekletilir?</h2>
    <p>Okuduğumuz araştırmalarda belirli bir dakika geçmiyor. Ölçü soğumadır: telve soğuyup kuruyana, fincanın dibi ve tabak ılıklığını kaybedene kadar beklenir.</p>
  </section>

  <section>
    <h2>Fincanın tabağa yapışması ne demek?</h2>
    <p>Muğla’da yapılan araştırmaya göre fincan soğuduğu halde tabaktan ayrılmıyorsa, tutulan dileklerin kabul olacağına inanılır. Böyle bir fincan zorlanarak açılmaz; zorla açıp bakan kişinin içine sıkıntı düşeceği söylenir.</p>
    <p>Bunlar halk inanışıdır, geleceğe dair bir bilgi vermez.</p>
  </section>

  <section>
    <h2>Tabağa da bakılır mı?</h2>
    <p>Evet. Fincandan sonra tabakta kalan fazla telve dökülür ve tabaktaki izler de yorumlanır. Muğla’da tabaktaki damlanın hızlı akması dileğin çabuk, yavaş akması geç gerçekleşeceğine yorulur.</p>
  </section>

  <section>
    <h2>Gelenekte dikkat edilenler</h2>
    <ul>
      <li>Kahveyi, falına bakılacak kişi kendisi içer.</li>
      <li>Kahve fincanın hep aynı yerinden içilir.</li>
      <li>Su, kahveden önce içilir.</li>
      <li>Aynı fincan ve tabak, aynı gün ikinci bir fal için kullanılmaz.</li>
      <li>Fal bittikten sonra fincan yeniden tabağa kapatılmaz.</li>
    </ul>
  </section>

  <section class="how">
    <h2>Fincanını açtıktan sonra</h2>
    <p>Fincanın soğuyup açılınca içini üç açıdan, tabağını bir kez fotoğrafla. Fincan Atlası telvede bulduğu sembolleri fotoğrafın üzerinde işaretler ve anlamlarını yorumunda anlatır.</p>
    <a class="btn-primary" data-store href="{S.PLAY}">Fincanını uygulamada analiz et</a>
    <div class="stores">
      <a class="store" href="{S.APP_STORE}"><span class="ficon mz ios" aria-hidden="true"></span><span><small>iPhone için</small>App Store</span></a>
      <a class="store" href="{S.PLAY}"><span class="ficon mz play" aria-hidden="true"></span><span><small>Android için</small>Google Play</span></a>
    </div>
    <p class="note">{E(S.UCRETSIZ_NOT)}</p>
  </section>

  <section>
    <h2>Sırada ne var?</h2>
    <div class="cards">
{S.kart("/rehber/kahve-fali-nasil-bakilir/", "telefon", "Kahve falı nasıl bakılır?", "Fincanı fotoğraflamaktan yorumu okumaya adım adım")}
{S.kart("/semboller/", "liste", "Kahve falı sembolleri", f"{S.toplam(S.veri())} sembol ve anlamları")}
{S.kart(S.YAPAY_ZEKA_YOLU, "telefon", "Yapay zekâ ile kahve falı", "Neyi arar, ne kadar emin olur, nerede yanılır")}
{S.kart(S.HAYVAN_YOLU, "at", "Hayvan sembolleri", "Telvedeki şekilleri ve anlamları")}
    </div>
  </section>

  <section>
    <h2>Kaynaklar</h2>
    <ul>
{kaynaklar}
    </ul>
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
    S.yaz(HEDEF, sayfa())
    if a.sitemap:
        S.sitemap_guncelle([YOL])


if __name__ == "__main__":
    main()
