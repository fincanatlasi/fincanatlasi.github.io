#!/usr/bin/env python3
"""Rehber sayfası: /rehber/yapay-zeka-kahve-fali/

Kullanım (depo kökünden):  python3 scripts/yapay_zeka.py [--sitemap]

Yöntem bilgisi uygulamanın kendi kodundan (12 sembol, en çok 6 işaret, güven eşikleri 0,35 / 0,55 / 0,75) ve gizlilik
politikasından okunmuştur (2027-01-02). Görüntü okumanın sınırları model sağlayıcısının belgesindendir. Başka ürünle
karşılaştırma yapılmaz, geleceğe dair vaat yazılmaz. Uygulamada eşik ya da sembol listesi değişirse bu sayfa da güncellenir.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import semboller as S  # noqa: E402

E = S.E
YOL = S.YAPAY_ZEKA_YOLU
HEDEF = S.KOK / YOL.strip("/") / "index.html"

KAYNAKLAR = [
    ("Anthropic, “Vision: Limitations” (görüntü okuyan modelin sınırları, İngilizce)",
     "https://platform.claude.com/docs/en/build-with-claude/vision"),
    ("İmran Gündüz Alptürker, “‘Fala İnanma Falsız Kalma’ Sözünün Gücüyle Dönüşen/Genişleyen Bağlam: ‘Kahve Falı’ Uygulamaları”, 2021",
     "https://dergipark.org.tr/en/download/article-file/1938742"),
]

ADIMLAR = [
    ("Fotoğraflar kontrol edilir", "Fincanın içi üç açıdan, tabak bir kez çekilir. Bulanık, karanlık ya da uzak fotoğrafta uygulama yeniden çekmeni ister."),
    ("Telvede şekil aranır", "Yapay zekâ 12 sembole bakar: kuş, yol, kalp, anahtar, köprü, yıldız, ağaç, balık, dağ, hilal, halka ve çiçek. En çok altı şekil seçer."),
    ("Şekiller işaretlenir", "Bulunan her şeklin yeri fotoğrafın üzerinde çizilir ve yanına güven seviyesi yazılır."),
    ("Yorum yazılır", "Yorum, işaretlenen sembollerin gelenekteki anlamlarından ve telvenin genel görünümünden yola çıkar."),
]

SEVIYELER = [
    ("Yüksek", "%75 ve üzeri", "Şekil sembole açıkça benziyor."),
    ("Orta", "%55–74", "Şekil sembolü andırıyor."),
    ("Düşük", "%35–54", "Belli belirsiz; yorumda olasılık olarak geçer."),
]

KOMUT = (
    "Sana Türk kahvesi fincanımın içinin ve tabağının fotoğraflarını gönderiyorum. Önce telvede gerçekten gördüğün şekilleri "
    "listele: her biri için hangi fotoğrafta ve nerede olduğunu, neye benzediğini ve ne kadar emin olduğunu yaz. Emin olmadığın "
    "şekli uydurma; net bir şey yoksa bunu söyle. Sonra bu şekillerin kahve falı geleneğindeki anlamlarıyla kısa ve sıcak bir yorum "
    "yaz. Geleceği biliyormuş gibi konuşma; sağlık, para ve hukuk konusunda öğüt verme."
)


def sayfa() -> str:
    url = f"{S.SITE}{YOL}"
    title = "Yapay Zekâ ile Kahve Falı Nasıl Bakılır? · Fincan Atlası"
    h1 = "Yapay zekâ ile kahve falı nasıl bakılır?"
    desc = ("Yapay zekâ kahve falına nasıl bakar? Fotoğrafta neyi arar, ne kadar emin olur, nerede yanılır? "
            "Fincan Atlası’nın yöntemi ve örnek bir fal komutu.")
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
            {"@type": "ListItem", "position": 2, "name": "Yapay zekâ ile kahve falı", "item": url},
        ],
    }
    kaynaklar = "\n".join(f'      <li><a href="{E(u)}" rel="noopener">{E(ad)}</a></li>' for ad, u in KAYNAKLAR)
    adimlar = "\n".join(f"      <li><strong>{E(b)}.</strong> {E(m)}</li>" for b, m in ADIMLAR)
    seviyeler = "\n".join(f"        <tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in SEVIYELER)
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
  <nav class="crumbs" aria-label="Sayfa yolu"><a href="/">Ana sayfa</a> › <span>Yapay zekâ ile kahve falı</span></nav>

  <h1>{E(h1)}</h1>

  <p class="answer"><strong>Kısa cevap:</strong> Fincanının ve tabağının fotoğrafını çekersin. Yapay zekâ telvede sembollere benzeyen şekilleri arar, yerlerini işaretler ve gelenekteki anlamlarıyla bir yorum yazar. Geleceği bilmez; fotoğrafta gördüğünü yorumlar.</p>
  <p class="meta-line">Bu sayfa Fincan Atlası’nın kendi yöntemini anlatır. Başka uygulamalar farklı çalışabilir.</p>

  <section>
    <h2>Yapay zekâ fincana nasıl bakar?</h2>
    <ol>
{adimlar}
    </ol>
  </section>

  <section>
    <h2>Gördüğü şekilden ne kadar emin?</h2>
    <p>Telvedeki izler çoğu zaman tam bir resim değildir. Bu yüzden her sembolün yanında bir güven seviyesi görürsün. %35’in altında kalan şekiller hiç gösterilmez.</p>
    <table class="tips">
      <thead><tr><th scope="col">Seviye</th><th scope="col">Güven</th><th scope="col">Anlamı</th></tr></thead>
      <tbody>
{seviyeler}
      </tbody>
    </table>
    <p>Bu yüzde, şeklin sembole ne kadar benzediğini anlatır. Yorumun gerçekleşme ihtimali değildir.</p>
  </section>

  <section>
    <h2>Yapay zekâ nerede yanılır?</h2>
    <ul>
      <li><strong>Kötü fotoğrafta.</strong> Görüntü okuyan modeller düşük kaliteli ya da yan dönmüş fotoğraflarda hata yapabilir, olmayan bir şeyi görebilir.</li>
      <li><strong>Tam yer göstermede.</strong> Çizilen sınırlar yaklaşıktır; işaret şeklin biraz dışına taşabilir.</li>
      <li><strong>Listesinde olmayan şekilde.</strong> Analiz 12 sembolle sınırlıdır. Fincanında başka bir şey görüyorsan <a href="/semboller/">sembol listesinden</a> anlamına kendin bakabilirsin.</li>
    </ul>
    <p>Sembol ayrıntısında “Ben de bunu gördüm”, “Başka bir şeye benziyor” ya da “Göremedim” diyerek kendi gözünü de işin içine katabilirsin.</p>
  </section>

  <section>
    <h2>Yapay zekâ geleceği söyleyebilir mi?</h2>
    <p>Hayır. Fotoğraflarına, sembollerin gelenekteki anlamlarına ve profilindeki birkaç bilgiye (yaşın ve burcun gibi) bakar; gelecekten haber veren bir kaynağı yoktur. Yorumu bir arkadaş sohbeti gibi, eğlenmek ve düşünmek için oku.</p>
    <p>Fincan fotoğrafı gönderip fal baktırmak yapay zekâyla başlamadı. 2021’de yayımlanan bir halkbilimi çalışması, telefondaki kahve falı uygulamalarını geleneğin dijital ortamda süren bir biçimi, “sanal gelenek” olarak ele alır.</p>
  </section>

  <section>
    <h2>Yapay zekâya kahve falı için ne yazılır?</h2>
    <p>Fotoğraf okuyabilen genel bir yapay zekâ asistanı kullanıyorsan şu komutla başlayabilirsin:</p>
    <blockquote class="komut">{E(KOMUT)}</blockquote>
    <p>Fincanın içini üstten ve iki yandan, tabağı ayrıca çek. Fotoğrafta yüz, belge ya da başka kişiler görünmesin. Fincan Atlası’nda komut yazman gerekmez.</p>
  </section>

  <section>
    <h2>Fotoğrafların nereye gider?</h2>
    <p>Fincan Atlası’nda fotoğrafların, sembolleri bulmak ve yorumu yazmak için ABD’deki yapay zekâ sağlayıcımız Anthropic’e gönderilir. Bunun için ilk kahve falından önce açık rızan istenir. Ayrıntılar <a href="/gizlilik/#ai">Gizlilik Politikası</a>’nda.</p>
  </section>

  <section class="how">
    <h2>Kendi fincanında dene</h2>
    <p>Dört fotoğraf yeter: fincanın içi üç açıdan, tabak bir kez. Bulunan sembolleri fotoğrafın üzerinde görür, yorumunu okursun.</p>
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
{S.kart(S.KAPATMA_YOLU, "fincan", "Fincan nasıl kapatılır?", "Bekleme süresi ve fincanın tabağa yapışması")}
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
