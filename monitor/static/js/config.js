/*
 * JSON config ekranı (jQuery + AJAX + DOM)
 *  - Label ekleme / kaldırma (AJAX), kart alanlarının otomatik kaydı (AJAX)
 *  - Değer girilirken anında doğrulama (sayı mı, aralıkta mı, saat/tarih/karakter geçerli mi)
 *  - Config testi (AJAX): bulgular listelenir, hatalı kartlar kırmızı olur, JSON indirme açılır/kapanır
 * Bu ekran hiçbir veriyi encode etmez ve simülatörle haberleşmez.
 */
(() => {
  const AYAR = JSON.parse(document.getElementById('ayar').textContent);
  const esc = t => $('<div>').text(t ?? '').html();
  const g = x => String(Number(x.toPrecision(10)));          // 170.0 -> "170"
  const SONUC = { BASARILI: ['pill-ok', 'BAŞARILI'], UYARILI: ['pill-warn', 'UYARILI'], BASARISIZ: ['pill-fail', 'BAŞARISIZ'] };

  // ------------------------------------------------------------------ kartın parametreleri
  // Admin'de alanlar kutulardan, diğer rollerde kartın data-* özniteliklerinden okunur.
  function param(kart) {
    const $k = $(kart), al = (ad, d) => { const $i = $k.find(`[name="${ad}"]`); return $i.length ? $i.val() : d; };
    return {
      kodlama: al('kodlama', $k.data('kodlama')), format: al('format', $k.data('format')),
      min: parseFloat(String(al('min_deger', $k.data('min'))).replace(',', '.')),
      max: parseFloat(String(al('max_deger', $k.data('max'))).replace(',', '.')),
      coz: parseFloat(String(al('cozunurluk', $k.data('coz'))).replace(',', '.')),
      lsb: parseInt(al('lsb', $k.data('lsb'))), msb: parseInt(al('msb', $k.data('msb'))),
      birim: al('birim', $k.data('birim')) || '',
    };
  }

  // ------------------------------------------------------------------ değer kuralları (sunucudaki config_test.py ile aynı)
  function sayiMi(v) { return /^[+-]?(\d+([.,]\d*)?|[.,]\d+)([eE][+-]?\d+)?$/.test(v.trim()); }
  function saatMi(v) { const m = v.trim().match(/^(\d{1,2})[:.](\d{2})$/); return m && +m[1] <= 23 && +m[2] <= 59; }
  function tarihMi(v) {
    const m = v.trim().match(/^(\d{2})[:./](\d{2})[:./](\d{2})$/);
    if (!m) return false;
    const d = new Date(2000 + +m[3], +m[2] - 1, +m[1]);
    return d.getDate() === +m[1] && d.getMonth() === +m[2] - 1;
  }

  function ipucu(p) {
    if (p.kodlama === 'char') return `Metin: en fazla ${Math.floor((p.msb - p.lsb + 1) / 7)} karakter (A–Z, 0–9, işaret)`;
    if (p.format === 'hr_min') return 'Saat: SS:DD (örn. 14:35)';
    if (p.format === 'date') return 'Tarih: GG:AA:YY (örn. 19:12:26)';
    if (p.min < p.max) return `Sayı: ${g(p.min)} … ${g(p.max)} ${p.birim}`.trim();
    return 'Sayı';
  }

  /** Döner: null (sorun yok) | {seviye: 'HATA'|'UYARI', mesaj} */
  function denetle(v, p) {
    v = (v || '').trim();
    if (!v) return { seviye: 'HATA', mesaj: 'Değer girilmedi.' };
    if (p.kodlama === 'char') {
      const kap = Math.floor((p.msb - p.lsb + 1) / 7);
      if (!/^[ -~]*$/.test(v)) return { seviye: 'HATA', mesaj: 'Yalnızca İngilizce harf, rakam ve işaret kullanılabilir (Türkçe harf yok).' };
      if (v.length > kap) return { seviye: 'HATA', mesaj: `En fazla ${kap} karakter girilebilir (bit ${p.lsb}–${p.msb}); ${v.length} karakter girildi.` };
      return null;
    }
    if (p.format === 'hr_min') return saatMi(v) ? null : { seviye: 'HATA', mesaj: 'Saat SS:DD biçiminde ve 00:00–23:59 arasında olmalı (örn. 14:35).' };
    if (p.format === 'date') return tarihMi(v) ? null : { seviye: 'HATA', mesaj: 'Tarih GG:AA:YY biçiminde ve geçerli olmalı (örn. 19:12:26).' };
    if (!sayiMi(v)) return { seviye: 'HATA', mesaj: `“${v}” bir sayı değil; bu label'a sayı girilmeli.` };
    const x = parseFloat(v.replace(',', '.'));
    if (p.min < p.max && (x < p.min || x > p.max))
      return { seviye: 'HATA', mesaj: `${g(x)} ${p.birim} izin verilen aralığın dışında (${g(p.min)} … ${g(p.max)} ${p.birim}).`.replace(/\s+/g, ' ') };
    if (p.kodlama === 'bcd') {
      const yuv = Math.round(x / p.coz) * p.coz;
      if (Math.abs(yuv - x) > p.coz * 1e-6) return { seviye: 'UYARI', mesaj: `Çözünürlük ${g(p.coz)}; simülatör değeri ${g(yuv)} olarak yuvarlar.` };
    }
    if (p.kodlama === 'bnr') {
      const sinir = p.coz * 2 ** (p.msb - p.lsb + 1);
      if (Math.abs(x) > sinir) return { seviye: 'UYARI', mesaj: `Bit ${p.lsb}–${p.msb} ve çözünürlük ${g(p.coz)} ile en fazla ±${g(sinir)} gösterilebilir.` };
    }
    return null;
  }

  // Kartın altındaki mesajı ve renklerini günceller
  function goster(kart, sonuc) {
    const $k = $(kart);
    $k.removeClass('kart-hata kart-uyari').toggleClass('kart-hata', sonuc?.seviye === 'HATA').toggleClass('kart-uyari', sonuc?.seviye === 'UYARI');
    $k.find('.deger-input').toggleClass('is-invalid', sonuc?.seviye === 'HATA');
    $k.find('.deger-mesaj').text(sonuc ? sonuc.mesaj : '')
      .toggleClass('text-danger', sonuc?.seviye === 'HATA').toggleClass('text-warning-emphasis', sonuc?.seviye === 'UYARI');
  }
  function kartDenetle(kart) {
    const p = param(kart);
    $(kart).find('.ipucu').text(ipucu(p));
    goster(kart, denetle($(kart).find('.deger-input').val(), p));
  }

  // ------------------------------------------------------------------ config değişti -> eski test geçersiz
  function configDegisti() {
    $('#btnJson').addClass('disabled');
    $('#jsonNot').text('İndirme düğmesi, test hatasız geçince açılır.');
    $('#testBilgi').html('<span class="text-warning-emphasis">Config değişti: JSON indirmek için tekrar test edin.</span>');
    $('#bulgular').empty();
    $('#bosMesaj').toggleClass('d-none', $('#kartlar .label-kart').length > 0);
  }

  // ------------------------------------------------------------------ kartı kaydet (AJAX)
  function kaydet(kart) {
    const $k = $(kart);
    const veri = $k.find('input[name], select[name]').serialize();
    $k.find('.alan-hata').empty(); $k.find('.kart-alanlar .is-invalid').removeClass('is-invalid');
    $.post($k.data('kaydet-url'), veri).done(r => {
      $k.find('.kayit-durum').text('✓ kaydedildi').stop(true).show().delay(1200).fadeOut(400);
      if (AYAR.admin) {                                       // başlık ve özet satırı güncellenir
        const v = ad => $k.find(`[name="${ad}"]`).val();
        $k.find('.lbl-no').first().text(v('label_oktal'));
        $k.find('.kart-ad').text(v('ad'));
        $k.find('.pill').first().text(v('kodlama').toUpperCase());
        $k.find('.kart-ozet').text(`TX ${v('tx_kanal')} · RX ${v('rx_kanal')} · ${v('bus_hizi')} · bit ${v('lsb')}–${v('msb')}`);
        $k.find('.input-group-text').text(v('birim'));
      }
      goster(kart, r.denetim[0] || null);
      configDegisti();
    }).fail(x => {
      const j = x.responseJSON || {};
      if (j.hatalar) {
        Object.entries(j.hatalar).forEach(([alan, mesajlar]) => {
          $k.find(`.alan-hata[data-alan="${alan}"]`).text(mesajlar.join(' '));
          $k.find(`[name="${alan}"]`).addClass('is-invalid');
        });
        App.toast('Kaydedilmedi: kırmızı alanları düzeltin.', 'err');
      } else App.toast(App.errorText(x), 'err');
    });
  }

  // Değer kutusu: yazarken anında kontrol, kutudan çıkınca kaydet
  $('#kartlar').on('input', '.deger-input', function () { kartDenetle($(this).closest('.label-kart')); });
  $('#kartlar').on('change', '.deger-input', function () { if (AYAR.yazabilir) kaydet($(this).closest('.label-kart')); });

  // Admin alanları: sayı alanına harf girilince anında uyarı, değişince kaydet
  $('#kartlar').on('input', '[data-tip]', function () {
    const $i = $(this), v = $i.val().trim();
    const ok = $i.data('tip') === 'tam' ? /^-?\d+$/.test(v) : sayiMi(v);
    $i.toggleClass('is-invalid', !ok);
    $i.siblings('.alan-hata').text(ok ? '' : ($i.data('tip') === 'tam' ? 'Tam sayı girilmeli.' : 'Sayı girilmeli.'));
    kartDenetle($i.closest('.label-kart'));
  });
  $('#kartlar').on('change', '.kart-alanlar input, .kart-alanlar select', function () {
    const kart = $(this).closest('.label-kart');
    kartDenetle(kart);
    kaydet(kart);
  });

  // ------------------------------------------------------------------ label ekleme
  function ekle(veri) {
    App.post(`/configler/${AYAR.id}/label/`, veri).done(r => {
      const $kart = $(r.html).hide().appendTo('#kartlar').fadeIn(200);
      App.toast(r.mesaj, 'ok');
      configDegisti();
      $('html, body').animate({ scrollTop: $kart.offset().top - 90 }, 250);
      $kart.find(AYAR.admin && veri.bos ? '[name="label_oktal"]' : '.deger-input').trigger('focus');
    });
  }
  $('#btnLabelEkle').on('click', () => {
    const id = $('#labelSec').val();
    if (!id) { App.toast('Önce listeden bir label seçin.', 'err'); $('#labelSec').trigger('focus'); return; }
    ekle({ label_id: id });
  });
  $('#btnBosLabel').on('click', () => ekle({ bos: '1' }));

  // Ortak silme (app.js) başarılı olunca
  $(document).ajaxSuccess((e, x, opt) => {
    if (opt.url.startsWith('/config-labelleri/') && opt.url.endsWith('/sil/')) setTimeout(configDegisti, 300);
  });

  // ------------------------------------------------------------------ test (AJAX)
  $('#btnTest').on('click', function () {
    const $b = $(this).prop('disabled', true).html('<span class="spinner-border spinner-border-sm"></span> Test ediliyor…');
    App.post(`/configler/${AYAR.id}/test/`).done(r => {
      const [cls, ad] = SONUC[r.sonuc];
      $('#testDurum').html(`<span class="pill ${cls}">${ad}</span> <span class="small text-muted">${r.hata} hata, ${r.uyari} uyarı · az önce · <a href="/testler/${r.calistirma_id}/">rapor</a></span>`);
      $('#bulgular').html(r.bulgular.map(b => `<li class="${b.seviye === 'HATA' ? 'hata' : 'uyari'}" data-kayit="${b.kayit_id ?? ''}">
          <span class="pill ${b.seviye === 'HATA' ? 'pill-fail' : 'pill-warn'}">${b.seviye}</span>
          ${b.label ? `<span class="lbl-no">${b.label}</span>` : ''} <b>${esc(b.kural_adi)}:</b> ${esc(b.mesaj)}</li>`).join(''));
      // Hatalı/uyarılı kartları işaretle
      $('#kartlar .label-kart').each(function () { goster(this, null); kartDenetle(this); });
      // Karttan anlaşılamayan bulgular (örn. aynı label iki kez) ilgili kartta gösterilir
      r.bulgular.forEach(b => {
        const $k = $(`#kart${b.kayit_id}`);
        if ($k.length && !$k.find('.deger-mesaj').text()) goster($k, b);
      });
      $('#testBilgi').html(r.json_izinli
        ? '<span class="text-success fw-semibold"><i class="bi bi-check-circle"></i> Test geçti.</span> JSON indirilebilir.' + (r.uyari ? ' Sarı uyarıları gözden geçirmeniz önerilir.' : '')
        : '<span class="text-danger fw-semibold"><i class="bi bi-x-circle"></i> Testte hata var.</span> Listedeki satıra tıklayarak ilgili label\'a gidin, düzeltin ve tekrar test edin.');
      $('#btnJson').toggleClass('disabled', !r.json_izinli);
      $('#jsonNot').text(r.json_izinli ? '' : 'İndirme düğmesi, test hatasız geçince açılır.');
      App.toast(`Test: ${ad}`, r.json_izinli ? 'ok' : 'err');
    }).always(() => $b.prop('disabled', false).html('<i class="bi bi-clipboard-check"></i> Tekrar test et'));
  });

  // Bulguya tıklayınca ilgili karta git
  $('#bulgular').on('click', 'li[data-kayit]', function () {
    const $k = $(`#kart${$(this).data('kayit')}`);
    if ($k.length) { $('html, body').animate({ scrollTop: $k.offset().top - 90 }, 250); $k.find('.deger-input').trigger('focus'); }
  });

  // ------------------------------------------------------------------ JSON önizleme
  $('#btnOnizle').on('click', () => {
    $.getJSON(`/api/configler/${AYAR.id}/json/`).done(j => $('#jsonIcerik').text(JSON.stringify(j, null, 2)).slideToggle(150));
  });
})();
