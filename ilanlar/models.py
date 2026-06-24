from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


class Kategori(models.Model):
    """Ürün kategorisi: Domates, Çilek, Elma vb."""
    ad = models.CharField(max_length=50, unique=True)

    class Meta:
        verbose_name = "Kategori"
        verbose_name_plural = "Kategoriler"
        ordering = ['ad']

    def __str__(self):
        return self.ad


class Sehir(models.Model):
    ad = models.CharField(max_length=50, unique=True)

    class Meta:
        verbose_name = "Şehir"
        verbose_name_plural = "Şehirler"
        ordering = ['ad']

    def __str__(self):
        return self.ad


class Ilce(models.Model):
    sehir = models.ForeignKey(Sehir, on_delete=models.CASCADE, related_name='ilceler')
    ad = models.CharField(max_length=50)

    class Meta:
        verbose_name = "İlçe"
        verbose_name_plural = "İlçeler"
        unique_together = ('sehir', 'ad')
        ordering = ['ad']

    def __str__(self):
        return f"{self.ad} / {self.sehir.ad}"


class Profil(models.Model):
    """Kullanıcıya ek bilgiler: telefon numarası, ilan vermek için gerekli iletişim bilgisi."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    telefon = models.CharField(max_length=20, help_text="Örn: 0532 123 45 67")

    def __str__(self):
        return f"{self.user.username} profili"


BIRIM_SECENEKLERI = [
    ('kg', 'Kilogram (kg)'),
    ('adet', 'Adet'),
    ('kasa', 'Kasa'),
    ('ton', 'Ton'),
    ('cuval', 'Çuval'),
]


class Ilan(models.Model):
    satici = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ilanlar')
    kategori = models.ForeignKey(Kategori, on_delete=models.PROTECT, related_name='ilanlar')
    baslik = models.CharField(max_length=120)
    aciklama = models.TextField(blank=True)
    miktar = models.DecimalField(max_digits=10, decimal_places=2)
    birim = models.CharField(max_length=10, choices=BIRIM_SECENEKLERI, default='kg')
    fiyat = models.DecimalField(max_digits=10, decimal_places=2, help_text="Birim fiyat (TL)")
    hasat_tarihi = models.DateField(help_text="Ürünün satışa hazır olacağı / hasat tarihi")
    sehir = models.ForeignKey(Sehir, on_delete=models.PROTECT, related_name='ilanlar')
    ilce = models.ForeignKey(Ilce, on_delete=models.PROTECT, related_name='ilanlar')
    fotograf = models.ImageField(
        upload_to='ilan_fotograflari/', blank=False, null=True,
        help_text="Kapak fotoğrafı zorunludur — fotoğraflı ilanlar daha güvenilir görünür.",
    )
    aktif = models.BooleanField(default=True, help_text="Pasif yapılan ilanlar listede görünmez")
    goruntulenme_sayisi = models.PositiveIntegerField(default=0)
    olusturulma_tarihi = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "İlan"
        verbose_name_plural = "İlanlar"
        ordering = ['-olusturulma_tarihi']

    def __str__(self):
        return f"{self.baslik} - {self.satici.username}"

    def get_absolute_url(self):
        return reverse('ilan_detay', args=[self.pk])

    @property
    def toplam_tutar(self):
        return self.miktar * self.fiyat

    @property
    def favori_sayisi(self):
        return self.favoriye_eklenenler.count()

    def goruntulenmeyi_artir(self):
        """Görüntülenme sayacını veritabanı seviyesinde (race-condition'a karşı
        güvenli şekilde) bir artırır."""
        Ilan.objects.filter(pk=self.pk).update(goruntulenme_sayisi=models.F('goruntulenme_sayisi') + 1)
        self.goruntulenme_sayisi += 1

    @classmethod
    def suresi_gecenleri_pasifle(cls):
        """Hasat tarihi geçmiş, hâlâ aktif ilanları pasife alır. Hem management
        command hem de anasayfa view'ı tarafından çağrılır, böylece cron
        kurulmasa da (geliştirme ortamında) ilanlar güncel kalır."""
        from datetime import date
        return cls.objects.filter(aktif=True, hasat_tarihi__lt=date.today()).update(aktif=False)


class IlanFotograf(models.Model):
    """İlanın 'fotograf' alanı kapak fotoğrafıdır; bu model ek galeri fotoğraflarını tutar."""
    ilan = models.ForeignKey(Ilan, on_delete=models.CASCADE, related_name='ek_fotograflar')
    gorsel = models.ImageField(upload_to='ilan_fotograflari/galeri/')
    sira = models.PositiveSmallIntegerField(default=0)
    yuklenme_tarihi = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "İlan Fotoğrafı"
        verbose_name_plural = "İlan Fotoğrafları"
        ordering = ['sira', 'yuklenme_tarihi']

    def __str__(self):
        return f"{self.ilan.baslik} - fotoğraf #{self.pk}"


class Favori(models.Model):
    """Bir kullanıcının bir ilanı favorilerine eklemesi."""
    kullanici = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favoriler')
    ilan = models.ForeignKey(Ilan, on_delete=models.CASCADE, related_name='favoriye_eklenenler')
    eklenme_tarihi = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Favori"
        verbose_name_plural = "Favoriler"
        unique_together = ('kullanici', 'ilan')
        ordering = ['-eklenme_tarihi']

    def __str__(self):
        return f"{self.kullanici.username} → {self.ilan.baslik}"


SIKAYET_SEBEPLERI = [
    ('yanlis_bilgi', 'Yanlış / yanıltıcı bilgi'),
    ('uygunsuz_icerik', 'Uygunsuz içerik'),
    ('sahte_ilan', 'Sahte ilan / dolandırıcılık şüphesi'),
    ('satildi', 'Ürün satıldı, ilan kaldırılmalı'),
    ('diger', 'Diğer'),
]


class Sikayet(models.Model):
    """Kullanıcıların bir ilanı moderasyon için bildirmesi."""
    ilan = models.ForeignKey(Ilan, on_delete=models.CASCADE, related_name='sikayetler')
    bildiren = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='bildirdigim_sikayetler')
    sebep = models.CharField(max_length=30, choices=SIKAYET_SEBEPLERI)
    aciklama = models.TextField(blank=True, help_text="İsteğe bağlı, ek detay verebilirsiniz.")
    olusturulma_tarihi = models.DateTimeField(auto_now_add=True)
    cozuldu = models.BooleanField(default=False, help_text="Yönetici bu bildiriyi inceleyip kapattı mı?")

    class Meta:
        verbose_name = "Şikâyet"
        verbose_name_plural = "Şikâyetler"
        ordering = ['-olusturulma_tarihi']

    def __str__(self):
        return f"{self.get_sebep_display()} - {self.ilan.baslik}"
