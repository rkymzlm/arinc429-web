"""Form ve doğrulama kuralları (sunucu tarafı doğrulama; istemci tarafı ek olarak JS ile yapılır)."""
import re

from django import forms

from .models import ConfigLabelleri, JsonConfigleri, Kullanicilar, LabelTanimlari, Roller


class BootstrapMixin:
    """Tüm alanlara Bootstrap sınıflarını ekler."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            w = f.widget
            if isinstance(w, forms.CheckboxInput):
                w.attrs.setdefault("class", "form-check-input")
            elif isinstance(w, forms.Select):
                w.attrs.setdefault("class", "form-select")
            else:
                w.attrs.setdefault("class", "form-control")


# ------------------------------------------------------------------ Kimlik
class GirisForm(BootstrapMixin, forms.Form):
    kullanici_adi = forms.CharField(label="Kullanıcı adı veya e-posta", max_length=100)
    parola = forms.CharField(label="Parola", widget=forms.PasswordInput)


class KayitForm(BootstrapMixin, forms.Form):
    ad = forms.CharField(max_length=50)
    soyad = forms.CharField(max_length=50)
    kullanici_adi = forms.CharField(label="Kullanıcı adı", max_length=30, min_length=3)
    eposta = forms.EmailField(label="E-posta", max_length=100)
    parola = forms.CharField(label="Parola", widget=forms.PasswordInput, min_length=8)
    parola2 = forms.CharField(label="Parola (tekrar)", widget=forms.PasswordInput)

    def clean_kullanici_adi(self):
        v = self.cleaned_data["kullanici_adi"].strip()
        if not re.fullmatch(r"[A-Za-z0-9_.]+", v):
            raise forms.ValidationError("Sadece harf, rakam, nokta ve alt çizgi kullanılabilir.")
        if Kullanicilar.objects.filter(kullanici_adi__iexact=v).exists():
            raise forms.ValidationError("Bu kullanıcı adı zaten alınmış.")
        return v

    def clean_eposta(self):
        v = self.cleaned_data["eposta"].strip().lower()
        if Kullanicilar.objects.filter(eposta__iexact=v).exists():
            raise forms.ValidationError("Bu e-posta ile kayıtlı bir hesap var.")
        return v

    def clean_parola(self):
        v = self.cleaned_data["parola"]
        if not (re.search(r"[A-Za-z]", v) and re.search(r"\d", v)):
            raise forms.ValidationError("Parola en az bir harf ve bir rakam içermelidir.")
        return v

    def clean(self):
        c = super().clean()
        if c.get("parola") and c.get("parola") != c.get("parola2"):
            self.add_error("parola2", "Parolalar eşleşmiyor.")
        return c


class KullaniciEkleForm(KayitForm):
    """Admin'in yeni kullanıcı formu: kayıt formu + rol seçimi."""
    rol = forms.ModelChoiceField(queryset=Roller.objects.all(), empty_label=None, label="Rol")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["rol"].widget.attrs["class"] = "form-select"


class ParolaDegistirForm(BootstrapMixin, forms.Form):
    mevcut = forms.CharField(label="Mevcut parola", widget=forms.PasswordInput)
    yeni = forms.CharField(label="Yeni parola", widget=forms.PasswordInput, min_length=8)
    yeni2 = forms.CharField(label="Yeni parola (tekrar)", widget=forms.PasswordInput)

    def clean(self):
        c = super().clean()
        if c.get("yeni") and c.get("yeni") != c.get("yeni2"):
            self.add_error("yeni2", "Parolalar eşleşmiyor.")
        return c


class KullaniciForm(BootstrapMixin, forms.ModelForm):
    """Admin'in kullanıcı düzenleme formu."""
    rol = forms.ModelChoiceField(queryset=Roller.objects.all(), empty_label=None)

    class Meta:
        model = Kullanicilar
        fields = ["ad", "soyad", "eposta", "rol", "aktif"]


# ------------------------------------------------------------------ Label parametreleri
class SayiAlani(forms.FloatField):
    """Ondalık sayı; virgül de kabul edilir (41,27). Harf girilirse hata verir."""
    default_error_messages = {"invalid": "Sayı girilmeli."}

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", forms.TextInput(attrs={"inputmode": "decimal"}))
        super().__init__(*args, **kwargs)

    def to_python(self, value):
        if isinstance(value, str):
            value = value.strip().replace(",", ".")
        return super().to_python(value)


class TamSayiAlani(forms.IntegerField):
    default_error_messages = {"invalid": "Tam sayı girilmeli."}

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", forms.TextInput(attrs={"inputmode": "numeric"}))
        super().__init__(*args, **kwargs)


LABEL_ALANLARI = ["label_oktal", "ad", "birim", "format", "lsb", "msb", "min_deger", "max_deger",
                  "cozunurluk", "kodlama", "rx_kanal", "tx_kanal", "bus_hizi"]
LABEL_ETIKETLERI = {
    "label_oktal": "Label (oktal)", "ad": "Ad (name)", "birim": "Birim (unit)", "format": "Format",
    "lsb": "LSB biti", "msb": "MSB biti", "min_deger": "Min", "max_deger": "Max",
    "cozunurluk": "Çözünürlük (resulotion)", "kodlama": "Kodlama (encoding)",
    "rx_kanal": "RX kanalı", "tx_kanal": "TX kanalı", "bus_hizi": "Bus hızı (H/L)", "deger": "Değer (value)",
}


class LabelParametreMixin:
    """Kütüphane label'ı ve config label'ı için ortak alan kuralları."""

    def _alanlari_hazirla(self):
        f = self.fields
        f["lsb"] = TamSayiAlani(label=LABEL_ETIKETLERI["lsb"], min_value=9, max_value=31)
        f["msb"] = TamSayiAlani(label=LABEL_ETIKETLERI["msb"], min_value=9, max_value=31)
        f["rx_kanal"] = TamSayiAlani(label=LABEL_ETIKETLERI["rx_kanal"], min_value=0, max_value=15)
        f["tx_kanal"] = TamSayiAlani(label=LABEL_ETIKETLERI["tx_kanal"], min_value=0, max_value=15)
        f["min_deger"] = SayiAlani(label=LABEL_ETIKETLERI["min_deger"])
        f["max_deger"] = SayiAlani(label=LABEL_ETIKETLERI["max_deger"])
        f["cozunurluk"] = SayiAlani(label=LABEL_ETIKETLERI["cozunurluk"])
        f["label_oktal"].widget.attrs.update({"maxlength": 3, "placeholder": "310"})
        f["format"].required = False
        f["birim"].required = False
        for ad, alan in f.items():
            alan.label = LABEL_ETIKETLERI.get(ad, alan.label)
            if isinstance(alan.widget, forms.Select):
                alan.widget.attrs["class"] = "form-select"
            elif not isinstance(alan.widget, forms.CheckboxInput):
                alan.widget.attrs["class"] = "form-control"

    def clean_label_oktal(self):
        v = self.cleaned_data["label_oktal"].strip()
        if not re.fullmatch(r"[0-3][0-7]{2}", v):
            raise forms.ValidationError("000–377 arası 3 haneli oktal sayı olmalı (8 ve 9 rakamı yok).")
        return v

    def clean_format(self):
        return self.cleaned_data.get("format") or None

    def clean_cozunurluk(self):
        v = self.cleaned_data["cozunurluk"]
        if v <= 0:
            raise forms.ValidationError("Çözünürlük 0'dan büyük olmalı.")
        return v

    def clean(self):
        c = super().clean()
        if c.get("lsb") is not None and c.get("msb") is not None and c["lsb"] > c["msb"]:
            self.add_error("msb", "MSB, LSB'den küçük olamaz.")
        if c.get("min_deger") is not None and c.get("max_deger") is not None and c["min_deger"] > c["max_deger"]:
            self.add_error("max_deger", "Max, Min'den küçük olamaz.")
        if c.get("format") and c.get("kodlama") != "bcd":
            self.add_error("format", "Saat/tarih formatı yalnızca BCD label'larda kullanılır.")
        return c


class LabelForm(LabelParametreMixin, forms.ModelForm):
    """Label kütüphanesi (yalnızca Admin)."""
    class Meta:
        model = LabelTanimlari
        fields = LABEL_ALANLARI + ["aktif"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._alanlari_hazirla()
        self.fields["aktif"].widget.attrs["class"] = "form-check-input"

    def clean(self):
        c = super().clean()
        if c.get("label_oktal") and c.get("tx_kanal") is not None:
            qs = LabelTanimlari.objects.filter(label_oktal=c["label_oktal"], tx_kanal=c["tx_kanal"])
            if self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error("label_oktal", "Bu label bu TX kanalında kütüphanede zaten var.")
        return c


class ConfigLabelAdminForm(LabelParametreMixin, forms.ModelForm):
    """Config'teki label: Admin her alanı değiştirebilir."""
    class Meta:
        model = ConfigLabelleri
        fields = LABEL_ALANLARI + ["deger"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._alanlari_hazirla()
        self.fields["deger"].required = False


class ConfigLabelDegerForm(forms.ModelForm):
    """Config'teki label: Mühendis yalnızca değeri girer."""
    class Meta:
        model = ConfigLabelleri
        fields = ["deger"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["deger"].required = False


# ------------------------------------------------------------------ JSON config
class ConfigForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = JsonConfigleri
        fields = ["config_adi", "aciklama"]
        labels = {"config_adi": "Config adı", "aciklama": "Açıklama"}
        widgets = {"aciklama": forms.Textarea(attrs={"rows": 2}),
                   "config_adi": forms.TextInput(attrs={"placeholder": "Örn. Seyir testi"})}
        help_texts = {"config_adi": "İndirilen dosyanın adında da kullanılır.",
                      "aciklama": "İsteğe bağlı: testin amacı."}
