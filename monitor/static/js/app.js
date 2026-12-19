/*
 * Ortak istemci kodu (jQuery)
 *  - Tüm AJAX isteklerine CSRF başlığı eklenir
 *  - App.toast(): DOM'a bildirim ekler
 *  - data-sil-url öznitelikli butonlar: AJAX ile silme + satırı DOM'dan kaldırma
 */
const App = (() => {
  // CSRF jetonu base.html'deki <meta name="csrf-token"> etiketinden okunur
  $.ajaxSetup({
    headers: { 'X-CSRFToken': $('meta[name="csrf-token"]').attr('content'), 'X-Requested-With': 'XMLHttpRequest' },
  });

  function toast(msg, type = 'info') {
    const $t = $('<div class="toast-msg"></div>').addClass(type).text(msg);
    $('#toastZone').append($t);
    setTimeout(() => $t.fadeOut(300, () => $t.remove()), 3200);
  }

  function errorText(xhr) {
    const j = xhr.responseJSON || {};
    if (j.hata) return j.hata;
    if (j.hatalar) return Object.values(j.hatalar).flat().map(e => e.message || e).join(' ');
    return 'İstek başarısız (' + xhr.status + ')';
  }

  function post(url, data) {
    return $.post(url, data || {}).fail(xhr => toast(errorText(xhr), 'err'));
  }

  function fmt(v, digits = 0) {
    if (v === null || v === undefined || Number.isNaN(v)) return '—';
    return Number(v).toLocaleString('tr-TR', { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: false });
  }

  // --- Genel AJAX silme
  $(document).on('click', '[data-sil-url]', function () {
    const $b = $(this);
    if (!confirm($b.data('onay') || 'Bu kaydı silmek istediğinize emin misiniz?')) return;
    post($b.data('sil-url')).done(r => {
      toast(r.mesaj || 'Silindi', 'ok');
      $b.closest('tr, .silinecek').fadeOut(250, function () { $(this).remove(); });
    });
  });

  // --- Mobil menü
  $(document).on('click', '#menuToggle', () => $('.sidebar').toggleClass('open'));

  return { toast, post, fmt, errorText };
})();
