from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Ilan, Profil, Ilce, Kategori, Sikayet, SIKAYET_SEBEPLERI


class GirisFormu(AuthenticationForm):
    """Standart giriş formu, ama pasif (e-postası doğrulanmamış) hesaplar için
    Türkçe ve yönlendirici bir hata mesajı verir.

    Not: Django'nun varsayılan ModelBackend'i, pasif kullanıcıları authenticate()
    aşamasında zaten filtreler; bu durumda confirm_login_allowed() hiç
    çağrılmaz. Bu yüzden şifrenin doğru olup olmadığını burada elle kontrol
    ediyoruz — sadece şifre doğruysa "hesabınız pasif" mesajını gösteriyoruz,
    aksi halde normal "kullanıcı adı veya şifre hatalı" akışına bırakıyoruz."""

    def clean(self):
        username = self.cleaned_data.get('username')
        password = self.cleaned_data.get('password')
        if username and password:
            kullanici = User.objects.filter(username=username).first()
            if kullanici and not kullanici.is_active and kullanici.check_password(password):
                raise forms.ValidationError(
                    "Hesabınız henüz doğrulanmadı. Üye olurken size gönderilen "
                    "e-postadaki bağlantıya tıklamanız gerekiyor. E-postayı "
                    "bulamadıysanız aşağıdaki bağlantıdan yeniden gönderebilirsiniz.",
                    code='inactive',
                )
        return super().clean()


class KayitFormu(UserCreationForm):
    """Üye olma formu: kullanıcı adı, e-posta, şifre + telefon (Profil için)."""
    email = forms.EmailField(required=True, label="E-posta")
    telefon = forms.CharField(max_length=20, required=True, label="Telefon",
                               help_text="Alıcıların size ulaşabilmesi için gerekli.")
    kvkk_onay = forms.BooleanField(
        required=True,
        label="KVKK Aydınlatma Metni'ni okudum, kabul ediyorum.",
        error_messages={'required': "Üye olmak için KVKK Aydınlatma Metni'ni kabul etmeniz gerekir."},
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        # Hesap, e-posta doğrulanana kadar pasif kalır (giriş yapılamaz).
        user.is_active = False
        if commit:
            user.save()
            Profil.objects.create(user=user, telefon=self.cleaned_data['telefon'])
        return user


class IlanFormu(forms.ModelForm):
    yeni_kategori = forms.CharField(
        max_length=50, required=False, label="Listede yok mu? Yeni ürün ekleyin",
        help_text="Ürününüz listede yoksa adını buraya yazın, otomatik olarak eklenir.",
        widget=forms.TextInput(attrs={'placeholder': 'Örn: Bamya'}),
    )

    class Meta:
        model = Ilan
        fields = ['kategori', 'baslik', 'aciklama', 'miktar', 'birim', 'fiyat',
                  'hasat_tarihi', 'sehir', 'ilce', 'fotograf']
        labels = {
            'kategori': 'Ürün Kategorisi',
            'fotograf': 'Kapak Fotoğrafı',
        }
        widgets = {
            'hasat_tarihi': forms.DateInput(attrs={'type': 'date'}),
            'aciklama': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['kategori'].required = False
        self.fields['kategori'].empty_label = "— Listeden seçin —"
        # Şehir seçilmeden ilçe boş başlar; JS ile dinamik doldurulacak.
        if self.instance.pk and self.instance.sehir_id:
            self.fields['ilce'].queryset = Ilce.objects.filter(sehir=self.instance.sehir_id)
        elif 'sehir' in self.data:
            try:
                sehir_id = int(self.data.get('sehir'))
                self.fields['ilce'].queryset = Ilce.objects.filter(sehir_id=sehir_id)
            except (ValueError, TypeError):
                self.fields['ilce'].queryset = Ilce.objects.none()
        else:
            self.fields['ilce'].queryset = Ilce.objects.none()

    def clean(self):
        cleaned_data = super().clean()
        kategori = cleaned_data.get('kategori')
        yeni_kategori_adi = (cleaned_data.get('yeni_kategori') or '').strip()

        if not kategori and not yeni_kategori_adi:
            raise forms.ValidationError(
                "Lütfen listeden bir kategori seçin veya yeni bir ürün adı yazın."
            )

        if yeni_kategori_adi:
            # Büyük/küçük harf farkını görmezden gelerek aynı üründen ikinci kez
            # oluşturulmasını önlüyoruz (örn. "domates" / "Domates").
            kategori = Kategori.objects.filter(ad__iexact=yeni_kategori_adi).first()
            if not kategori:
                kategori = Kategori.objects.create(ad=yeni_kategori_adi)
            cleaned_data['kategori'] = kategori

        return cleaned_data


SIRALAMA_SECENEKLERI = [
    ('en_yeni', 'En Yeni'),
    ('fiyat_artan', 'Fiyat: Artan'),
    ('fiyat_azalan', 'Fiyat: Azalan'),
]


class IlanFiltreFormu(forms.Form):
    kategori = forms.ModelChoiceField(queryset=None, required=False, empty_label="Tüm kategoriler")
    sehir = forms.ModelChoiceField(queryset=None, required=False, empty_label="Tüm şehirler")
    ilce = forms.ModelChoiceField(queryset=None, required=False, empty_label="Tüm ilçeler")
    min_fiyat = forms.DecimalField(required=False, label="Min. fiyat")
    max_fiyat = forms.DecimalField(required=False, label="Max. fiyat")
    sirala = forms.ChoiceField(choices=SIRALAMA_SECENEKLERI, required=False, label="Sırala", initial='en_yeni')

    def __init__(self, *args, **kwargs):
        from .models import Kategori, Sehir
        super().__init__(*args, **kwargs)
        self.fields['kategori'].queryset = Kategori.objects.all()
        self.fields['sehir'].queryset = Sehir.objects.all()
        sehir_id = self.data.get('sehir') if self.data else None
        if sehir_id:
            self.fields['ilce'].queryset = Ilce.objects.filter(sehir_id=sehir_id)
        else:
            self.fields['ilce'].queryset = Ilce.objects.all()


class SikayetFormu(forms.ModelForm):
    class Meta:
        model = Sikayet
        fields = ['sebep', 'aciklama']
        labels = {'sebep': 'Bildirme Sebebi', 'aciklama': 'Ek Açıklama (isteğe bağlı)'}
        widgets = {'aciklama': forms.Textarea(attrs={'rows': 4})}
