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
    "kaplumbaga": '<path d="M4 15a7 7 0 0 1 14 0Z"/><path d="M18 13.5c1-2 3.5-1.5 3.5.5 0 1.2-1.2 1.5-3.5 1"/><path d="M7 15v3"/><path d="M15 15v3"/><path d="m8.5 14 2.5-3 2.5 3"/>',
    "fil": '<path d="M3 19v-7a5 5 0 0 1 5-5h6a5 5 0 0 1 5 5v5a1.5 1.5 0 0 0 3 0"/><path d="M3 19h3v-4h5v4h3v-4"/><path d="M12 8c-1.5 3 0 6 3 5.5"/><path d="M16.5 11v.5"/>',
    "aslan": '<circle cx="12" cy="12" r="4.5"/><path d="M12 2.5 14 5l3-.8.8 3 3 .8-1 3 1.7 2-2.5 1.5v3l-3 .2-1.5 2.8-2.5-1.5L9.5 20.5 8 17.7l-3-.2v-3L2.5 13l1.7-2-1-3 3-.8.8-3 3 .8Z"/><path d="M10.5 11.5v.5"/><path d="M13.5 11.5v.5"/>',
    "tavsan": '<circle cx="12" cy="16" r="5.5"/><path d="M9.5 11C7 7 7 2.5 8.5 2.5S11 6 11 10.5"/><path d="M14.5 11C17 7 17 2.5 15.5 2.5S13 6 13 10.5"/><path d="M10 15v.5"/><path d="M14 15v.5"/>',
    "kelebek": '<path d="M12 7v12"/><path d="M12 11C9 4 3 4 3 8c0 3 3 5 9 5"/><path d="M12 11c3-7 9-7 9-3 0 3-3 5-9 5"/><path d="M12 13c-5 0-7 2-6 4.5S11 20 12 16"/><path d="M12 13c5 0 7 2 6 4.5S13 20 12 16"/><path d="m12 7-2-3"/><path d="m12 7 2-3"/>',
    "insan": '<circle cx="12" cy="5" r="2.5"/><path d="M12 7.5V15"/><path d="M7 10.5h10"/><path d="m12 15-3.5 6"/><path d="m12 15 3.5 6"/>',
    "at-nali": '<path d="M7 20H4.5v-2.2C3.5 16 3 14 3 12a9 9 0 0 1 18 0c0 2-.5 4-1.5 5.8V20H17v-3c1-1.5 1.5-3.2 1.5-5a6.5 6.5 0 0 0-13 0c0 1.8.5 3.5 1.5 5Z"/>',
    "horoz": '<path d="M7 9V6l1.5 1.2L10 5l1.5 2.2L13 6v4c0 2 1 3 3 3 2.5 0 4-2 4-6 2 5 1 12-6 12H12a6 6 0 0 1-5-6Z"/><path d="m7 9-3 1.5L7 12"/><path d="M10 9.5v.5"/><path d="M12 19v3"/><path d="M15 19v3"/>',
    "boga": '<path d="M6 9C3.5 9 2.5 7 3 4c1 2.5 3 3 5 3h8c2 0 4-.5 5-3 .5 3-.5 5-3 5"/><path d="M6 8v5c0 4 2.5 8 6 8s6-4 6-8V8"/><path d="M9.5 12v.5"/><path d="M14.5 12v.5"/><path d="M10 17h4"/>',
    "esek": '<path d="M9 9C7 7 6.5 3 7.5 2c1.5 0 3 3 3 6"/><path d="M15 9c2-2 2.5-6 1.5-7-1.5 0-3 3-3 6"/><path d="M8 9c0 5 1 12 4 12s4-7 4-12c-1-1.3-7-1.3-8 0Z"/><path d="M10.5 12v.5"/><path d="M13.5 12v.5"/><path d="M11 18h2"/>',
    "domuz": '<path d="M5 9 4 4l5 2"/><path d="m19 9 1-5-5 2"/><circle cx="12" cy="13" r="8"/><ellipse cx="12" cy="15" rx="3.5" ry="2.5"/><path d="M11 15v.2"/><path d="M13 15v.2"/><path d="M8.5 10.500v.5"/><path d="M15.5 10.500v.5"/>',
    "kopek-baligi": '<path d="M2 14c4-4 8-5 12-5 3 0 6 1.5 8 4-2 2.5-5 4-9 4-4 0-7-1-11-3Z"/><path d="M11 9c0-3 1-5 3-6 0 3 .5 4.5 2 6.3"/><path d="M12 17c0 2-1 3-2.5 4"/><path d="M2 14 1.5 9"/><path d="M2 14l.5 5"/><path d="M18.5 12v.3"/>',
    "ejderha": '<path d="M3 20c5 1 9-1 8-4s-6-2-6-6 4-6 8-5l4-2v3l4 2-2 2h-4"/><path d="M13 10c2 2 3 4 2 7"/><path d="M15 12c3-1 5 0 7 3-2-.3-3 .2-3.5 2-1-1-2-1-3.5 0"/>',
    "gelin": '<circle cx="12" cy="5" r="2.5"/><path d="M12 7.500c-2 0-3 1.5-3 4L5 21h14l-4-9.500c0-2.5-1-4-3-4Z"/><path d="M8 4c-2 3-3.5 7-4 11"/><path d="M16 4c2 3 3.5 7 4 11"/>',
    "melek": '<ellipse cx="12" cy="3" rx="2.5" ry="1"/><circle cx="12" cy="7.5" r="2"/><path d="M12 9.5 8.5 21h7Z"/><path d="M10.5 12C7 8 3 8 2 9c0 4 3 7 7.3 7"/><path d="M13.5 12C17 8 21 8 22 9c0 4-3 7-7.3 7"/>',
    "gozluk": '<circle cx="6" cy="14" r="4"/><circle cx="18" cy="14" r="4"/><path d="M10 13.500c1.2-1 2.8-1 4 0"/><path d="M2 13 4 6"/><path d="m22 13-2-7"/>',
    "harf": '<path d="M4 20 12 4l8 16"/><path d="M7 14h10"/>',
    "rakam": '<path d="M4 9h16"/><path d="M4 15h16"/><path d="M10 3 8 21"/><path d="m16 3-2 18"/>',
    "el": '<path d="M18 11V6a2 2 0 0 0-4 0"/><path d="M14 10V4a2 2 0 0 0-4 0v2"/><path d="M10 10.5V6a2 2 0 0 0-4 0v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/>',
    "liste": '<path d="M2 4.5A2.5 2.5 0 0 1 4.5 2H12v18H4.5A2.5 2.5 0 0 0 2 22.5v-18Z"/><path d="M22 4.5A2.5 2.5 0 0 0 19.5 2H12v18h7.5a2.5 2.5 0 0 1 2.5 2.5v-18Z"/>',
    "telefon": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M12 18h.01"/>',
    "kapi": '<path d="M6 22V3a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v19"/><path d="M2 22h20"/><path d="M14 12v.01"/>',
    "ev": '<path d="m3 10 9-7 9 7v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
    "gunes": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/>',
    "ayi": '<circle cx="6" cy="6" r="3"/><circle cx="18" cy="6" r="3"/><circle cx="12" cy="13" r="8"/><path d="M9 11h.01"/><path d="M15 11h.01"/><ellipse cx="12" cy="16" rx="2.5" ry="2"/>',
    "gul": '<circle cx="12" cy="8" r="6"/><path d="M12 5a3 3 0 1 1-3 3"/><path d="M12 8a1.5 1.5 0 0 1 1.5 1.5"/><path d="M12 14v8"/><path d="M12 19c-3 0-4-1-5-3 3 0 4 1 5 3z"/>',
    "ok": '<path d="M7 17 17 7"/><path d="M8 7h9v9"/>',
    "balon": '<path d="M12 16c-4 0-6-4-6-8a6 6 0 0 1 12 0c0 4-2 8-6 8z"/><path d="m10.5 18 1.5-2 1.5 2z"/><path d="M12 18c0 2-2 2-1 4"/>',
    "fincan": '<path d="M17 8h1a4 4 0 1 1 0 8h-1"/><path d="M3 8h14v9a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4Z"/><path d="M6 2v2"/><path d="M10 2v2"/><path d="M14 2v2"/>',
    "ucgen": '<path d="M12 3 2 20h20z"/>',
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


HAYVANLAR = ["at", "kus", "balik", "yilan", "kedi", "kopek", "deve", "aslan", "fil", "tavsan", "kaplumbaga", "kelebek", "horoz", "boga", "esek", "domuz", "kopek-baligi", "ayi"]
HAYVAN_YOLU = "/semboller/hayvanlar/"
KAPATMA_YOLU = "/rehber/kahve-fali-fincani-nasil-kapatilir/"
YAPAY_ZEKA_YOLU = "/rehber/yapay-zeka-kahve-fali/"
TURLER = {"hayvan": "Diğer hayvanlar", "doga": "Doğa ve bitkiler", "esya": "Eşyalar ve yapılar", "sekil": "Şekiller ve izler"}


# Telvedeki şekli birbirine yakın semboller. Karşılaştırma metni sözlükteki "gorunum" alanlarıdır; yeni anlam yazılmaz.
BENZER = {
    "kus": ["kelebek", "balik", "horoz"], "yol": ["yilan", "kopru", "ok"], "kalp": ["cicek", "halka"], "anahtar": ["halka", "yol"],
    "kopru": ["hilal", "dag", "at-nali"], "yildiz": ["cicek", "goz", "gunes"], "agac": ["insan", "cicek"], "balik": ["kus", "goz", "kopek-baligi"],
    "dag": ["deve", "kopru", "ucgen"], "hilal": ["kopru", "halka", "at-nali"], "halka": ["goz", "hilal"], "cicek": ["yildiz", "kelebek", "gul"],
    "kedi": ["tavsan", "kopek", "aslan"], "kopek": ["kedi", "aslan", "at"], "at": ["deve", "kopek"],
    "yilan": ["yol", "hilal", "ejderha"], "deve": ["at", "dag", "kaplumbaga"], "goz": ["halka", "balik", "gozluk"],
    "kaplumbaga": ["deve", "balik"], "fil": ["deve", "at"], "aslan": ["kedi", "kopek"], "tavsan": ["kedi", "kopek"],
    "kelebek": ["kus", "cicek"], "insan": ["agac", "anahtar", "melek"], "at-nali": ["hilal", "kopru", "halka"],
    "horoz": ["kus", "aslan"], "boga": ["domuz", "fil"], "esek": ["at", "tavsan"], "domuz": ["boga", "kopek", "ayi"],
    "kopek-baligi": ["balik", "yilan"], "ejderha": ["yilan", "kus"], "gelin": ["insan", "melek"],
    "melek": ["insan", "kelebek", "gelin"], "gozluk": ["goz", "halka"], "harf": ["rakam", "yol"], "rakam": ["harf", "yilan"],
    "kapi": ["ev", "insan"], "ev": ["kapi", "ucgen"], "gunes": ["yildiz", "cicek", "goz"], "ayi": ["kedi", "kopek", "fil"],
    "gul": ["cicek", "balon"], "ok": ["yol", "anahtar", "ucgen"], "balon": ["gul", "anahtar"], "ucgen": ["dag", "ev", "ok"],
}


def yayin_tarihi(hedef: Path) -> str:
    """Sayfa yeniden üretilince ilk yayın tarihi değişmez."""
    if hedef.exists():
        m = re.search(r'"datePublished": "([^"]+)"', hedef.read_text(encoding="utf-8"))
        if m:
            return m.group(1)
    return BUGUN


def veri() -> dict:
    return json.loads((KOK / "data" / "semboller.json").read_text(encoding="utf-8"))


def toplam(d: dict) -> int:
    """Sitede anlamı bulunan sembol sayısı: kendi sayfası olanlar + sayfa içi bölümler + /semboller/ tablosu."""
    return len(d["semboller"]) + sum(len(s.get("ek", [])) for s in d["semboller"]) + len(d.get("liste", []))


def hayvan_sayisi(d: dict) -> int:
    return len(HAYVANLAR) + sum(x["tur"] == "hayvan" for x in d["liste"])


def gelenek_bolum(s: dict, d: dict) -> str:
    """Uygulama sözlüğündeki eş ad (alsoTr) ve yayımlanmış araştırmadaki gelenek anlamı; ikisi de kaynaksız yazılmaz."""
    out = ""
    adk = kucuk(s["ad"])
    for es in s.get("es_ad", []):
        out += f"""
  <section>
    <h2>Kahve falında {E(es)} görmek</h2>
    <p>Uygulamanın Sembol rehberi’nde “{E(es)}” diye ararsan {E(s['ad'])} sembolü çıkar; ikisi aynı anlamla okunur. {E(s['anlam'])}</p>
  </section>
"""
    if s.get("gelenek"):
        k = d["gelenek_kaynak"]
        ozne = s["es_ad"][0] if s.get("es_ad") else adk
        out += f"""
  <section>
    <h2>Gelenekte {E(ozne)} ne sayılır?</h2>
    <p>Muğla’daki kahve falı geleneğini inceleyen bir araştırmada, görüşülen kişiler {E(ozne)} şeklini <strong>{E(s['gelenek'])}</strong> olarak yorumlar. Aynı araştırmaya göre anlam, şeklin nasıl göründüğüne ve fincanın neresinde olduğuna göre değişir. Fincan Atlası’nın yorumu bundan farklı olabilir.</p>
    <p class="note">Kaynak: <a href="{E(k['url'])}" rel="noopener">{E(k['ad'])}</a>, s. {k['sayfa']}.</p>
  </section>
"""
    return out


def ek_bolum(s: dict, d: dict) -> str:
    """Ana sembolün sayfasında anlatılan yakın sembol (ör. yol → kapalı yol). Ayrı sayfa açılmaz."""
    out = ""
    for x in s.get("ek", []):
        adk = kucuk(x["ad"])
        out += f"""
  <section id="{x['capa']}">
    <h2>{E(x['ad'])} görmek ne anlama gelir?</h2>
    <p>{E(x['anlam'])}</p>
    <p><strong>Telvedeki şekli:</strong> {E(x['gorunum'])}.</p>
    <p>Sembol rehberinde {E(adk)} <strong>{E(d['bolumler'][x['bolum']])}</strong> konusundadır. Fincan analizi şu an {E(adk)} için ayrı bir arama yapmıyor; anlamı uygulamada Profil’deki Sembol rehberi’nde de var.</p>
  </section>
"""
    return out


def ilgili(s: dict, tum: list[dict], adet: int = 5) -> list[dict]:
    """Kendinden sonra gelenlerden başlar; bağlantılar hep aynı ilk sembollere yığılmaz."""
    i = tum.index(s)
    sirali = [x for x in tum[i + 1:] + tum[:i] if x["slug"] not in BENZER[s["slug"]]]
    ayni = [x for x in sirali if x["bolum"] == s["bolum"]][:3]
    diger = [x for x in sirali if x["bolum"] != s["bolum"]]
    # Elle verilen ilgili semboller (ör. at → at nalı) öne alınır.
    once = [x for x in tum if x["slug"] in s.get("ilgili", [])]
    return (once + [x for x in ayni + diger if x not in once])[:adet]


def kart(href: str, ikon: str, baslik: str, metin: str, es: list[str] = ()) -> str:
    ara = f' data-es="{E("|".join(es))}"' if es else ""
    return (
        f'<a class="link-card" href="{E(href)}"{ara}><span class="ficon">{svg(ikon)}</span>'
        f'<span><strong>{E(baslik)}</strong><small>{E(metin)}</small></span></a>'
    )


def sayfa(s: dict, d: dict) -> str:
    bolumler = d["bolumler"]
    bolum = bolumler[s["bolum"]]
    ad = s["ad"]
    adk = kucuk(ad)
    url = f"{SITE}/semboller/{s['slug']}/"
    title = f"Kahve Falında {s.get('ad_baslik', ad)} Görmek Ne Anlama Gelir? · Fincan Atlası"
    h1 = f"Kahve falında {adk} görmek ne anlama gelir?"
    anlam_kucuk = s["anlam"][0].lower() + s["anlam"][1:]
    # analizde: false → sembol uygulamanın Sembol rehberinde var, fincan analizinin 12 sembolünde yok.
    analizde = s.get("analizde", True)
    soru = "yorumda hangi bölümde yer alır?" if analizde else "hangi şekillerle karışabilir?"
    desc = f"Telvede {adk}: {anlam_kucuk} Fincanda nasıl görünür, {soru}"
    if len(desc) > 160:
        desc = f"Telvede {adk} ne anlama gelir, fincanda nasıl görünür, {soru} Fincan Atlası sembol sözlüğü."
    # Search Console'da görülen soru kalıbı için elle yazılmış açıklama (anlam yine sözlükten alınır).
    if s.get("aciklama"):
        desc = s["aciklama"]
    bolum_listesi = ", ".join(bolumler.values())

    ld_article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": h1[:110],
        "description": desc,
        "inLanguage": "tr",
        "mainEntityOfPage": url,
        "image": f"{SITE}/assets/og_image.png",
        "datePublished": yayin_tarihi(KOK / "semboller" / s["slug"] / "index.html"),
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

    # Analizde olmayan sembol için tanıma, işaretleme ya da "yorumunda anlatılır" iddiası yazılmaz.
    isaret = " Fincan Atlası bu biçime benzeyen bölgeyi fotoğrafın üzerinde işaretler ve ne kadar belirgin olduğunu gösterir." if analizde else ""
    how_baslik = f"Fincanında {E(adk)} var mı?" if analizde else "Fincanını uygulamada analiz et"

    if analizde:
        kaynak = "Fincan Atlası sembol sözlüğü"
        etiket = "Bölüm"
        yer_h2 = "Yorumda nerede yer alır?"
        yer = f"{E(ad)}, yorumunda <strong>{E(bolum)}</strong> başlığı altında anlatılır. Fincan Atlası yorumu beş bölümden oluşur: {E(bolum_listesi)}."
    else:
        kaynak = "Fincan Atlası sembol rehberi"
        if s.get("uygulama_adi"):
            kaynak += f" (uygulamadaki adı: {s['uygulama_adi']})"
        etiket = "Konu"
        yer_h2 = "Hangi konuyla ilgilidir?"
        yer = f"Fincan Atlası sembol rehberinde {E(adk)} <strong>{E(bolum)}</strong> konusundadır. Rehberdeki semboller beş konuya ayrılır: {E(bolum_listesi)}."
    # Yalnız rehberde olan sembolde analizin onu bulacağı izlenimi verilmez.
    analiz_notu = ""
    if not analizde and s.get("analiz_notu"):
        analiz_notu = f"\n    <p>Fincan analizi şu an bu sembolü aramıyor. Anlamını uygulamada Profil’deki Sembol rehberi’nde “{E(s.get('uygulama_adi', ad))}” adıyla bulursun.</p>"
    sozluk = {x["slug"]: x for x in d["semboller"]}
    benzerler = [sozluk[x] for x in BENZER[s["slug"]]]
    satirlar = "\n".join(
        [f'        <tr><th scope="row">{E(ad)}</th><td>{E(s["gorunum"])}</td></tr>']
        + [f'        <tr><th scope="row"><a href="/semboller/{x["slug"]}/">{E(x["ad"])}</a></th><td>{E(x["gorunum"])}</td></tr>' for x in benzerler]
    )

    kartlar = "\n".join(
        kart(f"/semboller/{x['slug']}/", x["slug"], x["ad"], bolumler[x["bolum"]]) for x in ilgili(s, d["semboller"])
    )
    if s["slug"] in HAYVANLAR:
        kartlar += "\n" + kart(HAYVAN_YOLU, "at", "Hayvan sembolleri", f"{hayvan_sayisi(d)} hayvan yan yana")
    kartlar += "\n" + kart("/semboller/", "liste", "Tüm semboller", f"{toplam(d)} sembol ve anlamları")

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
  <p class="meta-line">{etiket}: <strong>{E(bolum)}</strong> · Kaynak: {kaynak}</p>

  <section>
    <h2>Fincanda nasıl görünür?</h2>
    <p>{E(s['gorunum'])}.{isaret}</p>
  </section>
{ek_bolum(s, d)}{gelenek_bolum(s, d)}
  <section>
    <h2>Hangi şekillerle karışabilir?</h2>
    <p>Fincandaki şekilden emin değilsen ayrıntıları karşılaştır.</p>
    <table class="tips">
      <thead><tr><th scope="col">Sembol</th><th scope="col">Telvedeki şekli</th></tr></thead>
      <tbody>
{satirlar}
      </tbody>
    </table>
  </section>

  <section>
    <h2>{yer_h2}</h2>
    <p>{yer}</p>
  </section>

  <section class="how">
    <h2>{how_baslik}</h2>{analiz_notu}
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
  <a href="/semboller/">Kahve falı sembolleri</a> · <a href="/rehber/kahve-fali-nasil-bakilir/">Kahve falı nasıl bakılır?</a>
  <br><a href="/gizlilik/">Gizlilik Politikası</a> · <a href="/kosullar/">Kullanım Koşulları</a> · <a href="/hesap-silme/">Hesap silme</a>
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
    n = toplam(d)
    title = "Kahve Falı Sembolleri ve Anlamları · Fincan Atlası"
    desc = f"Telvede görülen {n} sembol ve anlamları: kuş, yol, kalp, balık, ağaç ve daha fazlası. Fincan Atlası sembol sözlüğü, eğlence amaçlı."
    gruplar = []
    for anahtar, bolum in bolumler.items():
        uyeler = [s for s in d["semboller"] if s["bolum"] == anahtar]
        if not uyeler:
            continue
        kartlar = "\n".join(kart(f"/semboller/{s['slug']}/", s["slug"], s["ad"], s["anlam"], s.get("es_ad", ())) for s in uyeler)
        gruplar.append(f'  <section data-grup>\n    <h2>{E(bolum)}</h2>\n    <div class="cards cards-wide">\n{kartlar}\n    </div>\n  </section>')
    # Kendi sayfası olmayan semboller: bölüm olanlar çapaya bağlanır, öbürleri yalnız burada anlatılır.
    for tur, baslik in TURLER.items():
        satir = [(x, f'<a href="/semboller/{s["slug"]}/#{x["capa"]}">{E(x["ad"])}</a>')
                 for s in d["semboller"] for x in s.get("ek", []) if x["tur"] == tur]
        satir += [(x, E(x["ad"])) for x in d["liste"] if x["tur"] == tur]
        tr = "\n".join(
            f'        <tr{" data-es=" + chr(34) + E("|".join(x["es_ad"])) + chr(34) if x.get("es_ad") else ""}>'
            f'<th scope="row">{ad}</th><td>{E(x["anlam"])}</td><td>{E(x["gorunum"])}</td></tr>' for x, ad in satir)
        gruplar.append(f"""  <section data-grup>
    <h2>{baslik}</h2>
    <table class="tips">
      <thead><tr><th scope="col">Sembol</th><th scope="col">Ne anlama gelebilir?</th><th scope="col">Telvedeki şekli</th></tr></thead>
      <tbody>
{tr}
      </tbody>
    </table>
  </section>""")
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
  <p class="lede">Fincan Atlası sembol sözlüğü ve sembol rehberinden {n} sembol, konularına göre. Her birinin fincanda nasıl göründüğünü ve ne anlama gelebileceğini burada ya da sembolün kendi sayfasında bulursun.</p>

  <div class="ara" role="search">
    <label for="sembol-ara">Sembol ara</label>
    <input id="sembol-ara" type="search" placeholder="Örn. kuş, yılan, anahtar" autocomplete="off" enterkeyhint="search">
  </div>

  <div id="ara-yok" class="ara-yok" hidden>
    <p><strong>“<span id="ara-sorgu"></span>” bu listede yok.</strong> Aradığın sembolü bize bildir; inceleyip eklemeye çalışalım.</p>
    <form id="istek-form" data-uc="{E(ISTEK_UC)}" data-anahtar="{E(ISTEK_ANAHTAR)}" novalidate>
      <label for="istek-sembol">Sembolün adı</label>
      <div class="istek-satir">
        <input id="istek-sembol" name="sembol" type="text" maxlength="40" autocomplete="off" required>
        <button type="submit" class="btn-ikincil">Bize bildir</button>
      </div>
      <input name="hp" type="text" tabindex="-1" autocomplete="off" aria-hidden="true" class="hp">
      <p id="istek-durum" class="istek-durum" role="status" aria-live="polite"></p>
      <p class="istek-not">Yazdığın sembol adı ve bu sayfanın adresi gönderilir. Kötüye kullanımı önlemek için IP adresinden kısa süreli bir özet üretilir. Adını ya da e-postanı istemiyoruz. <a href="/gizlilik/">Gizlilik Politikası</a></p>
    </form>
  </div>

{grup_html}

  <section>
    <h2>Konuya göre</h2>
    <div class="cards cards-wide">
{kart(HAYVAN_YOLU, "at", "Kahve falında hayvan sembolleri", f"{hayvan_sayisi(d)} hayvan: fincanda nasıl görünür, ne anlama gelebilir")}
    </div>
  </section>

  <section>
    <h2>Nasıl bakılır?</h2>
    <div class="cards cards-wide">
{kart("/rehber/kahve-fali-nasil-bakilir/", "telefon", "Kahve falı nasıl bakılır?", "Fincanı fotoğraflamaktan yorumu okumaya adım adım")}
{kart(KAPATMA_YOLU, "fincan", "Fincan nasıl kapatılır?", "Kapatma, bekleme süresi ve fincanın tabağa yapışması")}
{kart(YAPAY_ZEKA_YOLU, "telefon", "Yapay zekâ ile kahve falı", "Fotoğrafta neyi arar, ne kadar emin olur, nerede yanılır")}
{kart("/rehber/el-fali-nasil-bakilir/", "el", "El falı nasıl bakılır?", "Dört ana çizgi, yerleri ve anlamları")}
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
  <a href="/semboller/">Kahve falı sembolleri</a> · <a href="/rehber/kahve-fali-nasil-bakilir/">Kahve falı nasıl bakılır?</a>
  <br><a href="/gizlilik/">Gizlilik Politikası</a> · <a href="/kosullar/">Kullanım Koşulları</a> · <a href="/hesap-silme/">Hesap silme</a>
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


def yaz(hedef: Path, metin: str) -> bool:
    """Sayfayı yazar. Yalnız sembol sayısı değiştiyse eski güncelleme tarihi kalır ve False döner."""
    def sade(x: str) -> str:
        return re.sub(r"\b\d+ (sembol|hayvan)", r"N \1", re.sub(r'"dateModified": "[^"]+"', "", x))

    degisti = True
    if hedef.exists():
        eski = hedef.read_text(encoding="utf-8")
        if sade(eski) == sade(metin):
            degisti = False
            m = re.search(r'"dateModified": "[^"]+"', eski)
            if m:
                metin = re.sub(r'"dateModified": "[^"]+"', m.group(0), metin)
    hedef.parent.mkdir(parents=True, exist_ok=True)
    hedef.write_text(metin, encoding="utf-8")
    print("değişti:" if degisti else "yalnız sayı:", hedef.relative_to(KOK))
    return degisti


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
        if yaz(hedef, sayfa(s, d)):
            yollar.append(f"/semboller/{s['slug']}/")
    if not a.only:
        hedef = KOK / "semboller" / "index.html"
        if yaz(hedef, merkez(d)):
            yollar.insert(0, "/semboller/")
    if a.sitemap:
        sitemap_guncelle(yollar)
        print("sitemap güncellendi:", len(yollar))


if __name__ == "__main__":
    main()
