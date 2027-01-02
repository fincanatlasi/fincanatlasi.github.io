/* /semboller/ dizininde arama ve "listede yok, bize bildir" formu.
   Gövde: sembol adı, sayfa yolu, bot tuzağı (hp). Ad ya da e-posta istenmez. */
(function () {
  var kutu = document.getElementById('sembol-ara');
  var yok = document.getElementById('ara-yok');
  var form = document.getElementById('istek-form');
  if (!kutu || !yok || !form) return;

  function sade(s) {
    return (s || '').toLocaleLowerCase('tr-TR')
      .replace(/ı/g, 'i').replace(/ş/g, 's').replace(/ğ/g, 'g')
      .replace(/ü/g, 'u').replace(/ö/g, 'o').replace(/ç/g, 'c')
      .replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim();
  }

  var gruplar = Array.prototype.slice.call(document.querySelectorAll('[data-grup]'));
  var kartlar = Array.prototype.slice.call(document.querySelectorAll('[data-grup] .link-card, [data-grup] tbody tr'));
  kartlar.forEach(function (k) {
    k.dataset.ara = [k.querySelector('strong, th').textContent].concat((k.dataset.es || '').split('|'))
      .map(sade).filter(Boolean).join('|');
  });

  var alan = form.querySelector('[name=sembol]');
  var durum = document.getElementById('istek-durum');
  var dugme = form.querySelector('button');
  var sorguYazi = document.getElementById('ara-sorgu');

  function suz() {
    var q = sade(kutu.value);
    var bulunan = 0;
    kartlar.forEach(function (k) {
      // "yılan" → Yılan; "kuşlar", "yılan görmek" → kelime sembol adıyla başlıyorsa da eşleşir
      // "kum saati görmek" → iki kelimelik adlar sorgunun başında aranır; "yüzük" → Halka (data-es)
      var uy = !q || k.dataset.ara.split('|').some(function (ad) {
        return ad.indexOf(q) !== -1 || (ad.indexOf(' ') > 0 && q.indexOf(ad) === 0) || q.split(' ').some(function (w) {
          return w === ad || (ad.length >= 3 && w.indexOf(ad) === 0);
        });
      });
      k.hidden = !uy;
      if (uy) bulunan++;
    });
    gruplar.forEach(function (g) {
      g.hidden = !g.querySelector('.link-card:not([hidden]), tbody tr:not([hidden])');
    });
    var bos = q.length >= 2 && bulunan === 0;
    yok.hidden = !bos;
    if (bos) {
      sorguYazi.textContent = kutu.value.trim();
      if (!form.dataset.gonderildi) alan.value = kutu.value.trim().slice(0, 40);
    }
  }
  kutu.addEventListener('input', suz);

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var ad = alan.value.trim();
    if (!/^[\p{L}][\p{L} \-]{1,39}$/u.test(ad)) {
      durum.textContent = 'Lütfen yalnız harflerle 2–40 karakterlik bir sembol adı yaz.';
      return;
    }
    var uc = form.dataset.uc;
    if (!uc) { durum.textContent = 'Şu an gönderilemiyor, daha sonra tekrar dene.'; return; }
    dugme.disabled = true;
    durum.textContent = 'Gönderiliyor…';
    var basliklar = { 'Content-Type': 'application/json' };
    if (form.dataset.anahtar) basliklar.Authorization = 'Bearer ' + form.dataset.anahtar;
    fetch(uc, {
      method: 'POST',
      headers: basliklar,
      body: JSON.stringify({ sembol: ad, sayfa: location.pathname, hp: form.querySelector('[name=hp]').value })
    }).then(function (r) {
      if (r.ok) {
        form.dataset.gonderildi = '1';
        durum.textContent = 'Teşekkürler! "' + ad + '" sembolünü inceleyip eklemeye çalışacağız.';
        alan.value = '';
      } else if (r.status === 429) {
        durum.textContent = 'Kısa sürede çok fazla bildirim geldi. Biraz sonra tekrar dene.';
      } else if (r.status >= 500) {
        durum.textContent = 'Şu an gönderilemiyor, daha sonra tekrar dene.';
      } else {
        durum.textContent = 'Bu ad gönderilemedi. Yalnız harf kullanarak tekrar dene.';
      }
    }).catch(function () {
      durum.textContent = 'Bağlantı kurulamadı. Biraz sonra tekrar dene.';
    }).then(function () { dugme.disabled = false; });
  });
})();
