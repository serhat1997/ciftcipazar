from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Q
from django.core.paginator import Paginator
from django.utils.decorators import method_decorator
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.template.loader import render_to_string
from django.core.mail import send_mail
from django.conf import settings
from django_ratelimit.decorators import ratelimit

from .models import Ilan, Ilce, Sehir, IlanFotograf, Favori, Sikayet
from .forms import KayitFormu, IlanFormu, IlanFiltreFormu, GirisFormu, SikayetFormu

MAX_EK_FOTOGRAF = 6
ILAN_SAYFA_BOYUTU = 12

SIRALAMA_ESLESTIRME = {
    'fiyat_artan': ['fiyat'],
    'fiyat_azalan': ['-fiyat'],
    'en_yeni': ['-olusturulma_tarihi'],
}


def _favori_id_seti(request):
    """Giriş yapmış kullanıcının favoriye eklediği ilan id'lerinin kümesi.
    Kart şablonlarında favori butonunun durumunu belirlemek için kullanılır."""
    if not request.user.is_authenticated:
        return set()
    return set(Favori.objects.filter(kullanici=request.user).values_list('ilan_id', flat=True))


def anasayfa(request):
    Ilan.suresi_gecenleri_pasifle()

    ilanlar = Ilan.objects.filter(aktif=True).select_related('kategori', 'sehir', 'ilce', 'satici')
    form = IlanFiltreFormu(request.GET or None)
    sirala = request.GET.get('sirala', 'en_yeni')

    if form.is_valid():
        kategori = form.cleaned_data.get('kategori')
        sehir = form.cleaned_data.get('sehir')
        ilce = form.cleaned_data.get('ilce')
        min_fiyat = form.cleaned_data.get('min_fiyat')
        max_fiyat = form.cleaned_data.get('max_fiyat')
        sirala = form.cleaned_data.get('sirala') or sirala

        if kategori:
            ilanlar = ilanlar.filter(kategori=kategori)
        if sehir:
            ilanlar = ilanlar.filter(sehir=sehir)
        if ilce:
            ilanlar = ilanlar.filter(ilce=ilce)
        if min_fiyat is not None:
            ilanlar = ilanlar.filter(fiyat__gte=min_fiyat)
        if max_fiyat is not None:
            ilanlar = ilanlar.filter(fiyat__lte=max_fiyat)

    arama = request.GET.get('q', '').strip()
    if arama:
        ilanlar = ilanlar.filter(Q(baslik__icontains=arama) | Q(aciklama__icontains=arama))

    siralama_alanlari = SIRALAMA_ESLESTIRME.get(sirala, SIRALAMA_ESLESTIRME['en_yeni'])
    ilanlar = ilanlar.order_by(*siralama_alanlari)

    paginator = Paginator(ilanlar, ILAN_SAYFA_BOYUTU)
    sayfa_no = request.GET.get('sayfa')
    sayfa = paginator.get_page(sayfa_no)

    # Sayfa linklerinde mevcut filtreleri korumak için ?sayfa= dışındaki
    # querystring'i şablona ayrıca gönderiyoruz.
    querystring = request.GET.copy()
    querystring.pop('sayfa', None)

    return render(request, 'ilanlar/anasayfa.html', {
        'ilanlar': sayfa,
        'sayfa': sayfa,
        'form': form,
        'arama': arama,
        'sirala': sirala,
        'querystring': querystring.urlencode(),
        'favori_id_seti': _favori_id_seti(request),
    })


def ilan_detay(request, pk):
    ilan = get_object_or_404(
        Ilan.objects.select_related('kategori', 'sehir', 'ilce', 'satici', 'satici__profil'), pk=pk
    )
    if request.user != ilan.satici:
        ilan.goruntulenmeyi_artir()
    favorilerde_mi = request.user.is_authenticated and Favori.objects.filter(
        kullanici=request.user, ilan=ilan
    ).exists()
    return render(request, 'ilanlar/ilan_detay.html', {
        'ilan': ilan, 'favorilerde_mi': favorilerde_mi,
    })


@login_required
def ilan_olustur(request):
    if request.method == 'POST':
        form = IlanFormu(request.POST, request.FILES)
        if form.is_valid():
            ilan = form.save(commit=False)
            ilan.satici = request.user
            ilan.save()
            _ek_fotograflari_kaydet(request, ilan)
            messages.success(request, "İlanınız başarıyla yayınlandı.")
            return redirect('ilan_detay', pk=ilan.pk)
    else:
        form = IlanFormu()
    return render(request, 'ilanlar/ilan_form.html', {
        'form': form, 'baslik': 'Yeni İlan Ver', 'max_ek_fotograf': MAX_EK_FOTOGRAF,
    })


def _ek_fotograflari_kaydet(request, ilan):
    """request.FILES içindeki 'ek_fotograflar' alanından gelen tüm dosyaları
    IlanFotograf olarak kaydeder (en fazla MAX_EK_FOTOGRAF adet)."""
    dosyalar = request.FILES.getlist('ek_fotograflar')[:MAX_EK_FOTOGRAF]
    mevcut_sayi = ilan.ek_fotograflar.count()
    for i, dosya in enumerate(dosyalar):
        IlanFotograf.objects.create(ilan=ilan, gorsel=dosya, sira=mevcut_sayi + i)


@login_required
def ilan_duzenle(request, pk):
    ilan = get_object_or_404(Ilan, pk=pk, satici=request.user)
    if request.method == 'POST':
        form = IlanFormu(request.POST, request.FILES, instance=ilan)
        if form.is_valid():
            form.save()
            _ek_fotograflari_kaydet(request, ilan)
            messages.success(request, "İlan güncellendi.")
            return redirect('ilan_detay', pk=ilan.pk)
    else:
        form = IlanFormu(instance=ilan)
    return render(request, 'ilanlar/ilan_form.html', {
        'form': form, 'baslik': 'İlanı Düzenle', 'ilan': ilan, 'max_ek_fotograf': MAX_EK_FOTOGRAF,
    })


@login_required
def ilan_fotograf_sil(request, pk):
    """Bir ilana ait ek galeri fotoğrafını siler (sadece ilan sahibi)."""
    fotograf = get_object_or_404(IlanFotograf, pk=pk, ilan__satici=request.user)
    ilan_pk = fotograf.ilan_id
    if request.method == 'POST':
        fotograf.delete()
        messages.success(request, "Fotoğraf silindi.")
    return redirect('ilan_duzenle', pk=ilan_pk)


@login_required
def ilan_sil(request, pk):
    ilan = get_object_or_404(Ilan, pk=pk, satici=request.user)
    if request.method == 'POST':
        ilan.delete()
        messages.success(request, "İlan silindi.")
        return redirect('ilanlarim')
    return render(request, 'ilanlar/ilan_sil_onay.html', {'ilan': ilan})


@login_required
def ilanlarim(request):
    from django.db.models import Count
    ilanlar = Ilan.objects.filter(satici=request.user).annotate(
        favori_adedi=Count('favoriye_eklenenler', distinct=True)
    )
    return render(request, 'ilanlar/ilanlarim.html', {'ilanlar': ilanlar})


# ------------------------------------------------------------------
# Üyelik + e-posta doğrulama
# ------------------------------------------------------------------

def _dogrulama_eposta_gonder(request, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    dogrulama_linki = request.build_absolute_uri(f'/eposta-dogrula/{uid}/{token}/')
    konu = "Çiftçi Pazarı — E-posta Adresinizi Doğrulayın"
    mesaj = render_to_string('ilanlar/eposta/dogrulama_eposta.txt', {
        'kullanici': user, 'dogrulama_linki': dogrulama_linki,
    })
    send_mail(konu, mesaj, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=False)


@ratelimit(key='ip', rate='10/m', method='POST', block=True)
def kayit_ol(request):
    if request.method == 'POST':
        form = KayitFormu(request.POST)
        if form.is_valid():
            user = form.save()
            _dogrulama_eposta_gonder(request, user)
            return render(request, 'ilanlar/kayit_basarili.html', {'eposta': user.email})
    else:
        form = KayitFormu()
    return render(request, 'ilanlar/kayit.html', {'form': form})


def eposta_dogrula(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save(update_fields=['is_active'])
        login(request, user)
        messages.success(request, "E-posta adresiniz doğrulandı, hoş geldiniz!")
        return redirect('anasayfa')

    return render(request, 'ilanlar/eposta_dogrulama_basarisiz.html', status=400)


@ratelimit(key='ip', rate='5/m', method='POST', block=True)
def dogrulama_tekrar_gonder(request):
    if request.method == 'POST':
        kullanici_adi = request.POST.get('kullanici_adi', '').strip()
        user = User.objects.filter(username=kullanici_adi, is_active=False).first()
        if user:
            _dogrulama_eposta_gonder(request, user)
        # Kullanıcı var mı yok mu bilgisini sızdırmamak için her durumda aynı mesaj gösterilir.
        messages.success(
            request,
            "Hesabınız bulunduysa ve henüz doğrulanmadıysa, doğrulama e-postası yeniden gönderildi."
        )
        return redirect('giris')
    return render(request, 'ilanlar/dogrulama_tekrar_gonder.html')


def ilceler_json(request):
    """Şehir seçildiğinde ilçeleri AJAX ile döndürür (ilan formunda dinamik dropdown için)."""
    sehir_id = request.GET.get('sehir_id')
    ilceler = list(Ilce.objects.filter(sehir_id=sehir_id).values('id', 'ad'))
    return JsonResponse(ilceler, safe=False)


@method_decorator(ratelimit(key='ip', rate='10/m', method='POST', block=True), name='post')
class GirisView(LoginView):
    template_name = 'ilanlar/giris.html'
    authentication_form = GirisFormu


def kvkk(request):
    """KVKK Aydınlatma Metni — statik bilgilendirme sayfası."""
    return render(request, 'ilanlar/kvkk.html')


def cok_fazla_deneme(request, exception=None):
    """django-ratelimit, izin verilen istek sayısı aşıldığında bu view'ı çağırır."""
    messages.error(request, "Çok fazla deneme yaptınız. Lütfen birkaç dakika sonra tekrar deneyin.")
    return render(request, 'ilanlar/cok_fazla_deneme.html', status=429)


# ------------------------------------------------------------------
# Favoriler
# ------------------------------------------------------------------

@login_required
def favori_degistir(request, pk):
    """Bir ilanı favorilere ekler/çıkarır (toggle). Geldiği sayfaya geri döner."""
    ilan = get_object_or_404(Ilan, pk=pk)
    if request.method == 'POST':
        favori, olusturuldu = Favori.objects.get_or_create(kullanici=request.user, ilan=ilan)
        if not olusturuldu:
            favori.delete()
            messages.success(request, "İlan favorilerden çıkarıldı.")
        else:
            messages.success(request, "İlan favorilere eklendi.")
    sonraki = request.POST.get('next') or request.GET.get('next')
    if sonraki:
        return redirect(sonraki)
    return redirect('ilan_detay', pk=ilan.pk)


@login_required
def favorilerim(request):
    favoriler = (
        Favori.objects.filter(kullanici=request.user, ilan__aktif=True)
        .select_related('ilan', 'ilan__kategori', 'ilan__sehir', 'ilan__ilce', 'ilan__satici')
    )
    ilanlar = [f.ilan for f in favoriler]
    return render(request, 'ilanlar/favorilerim.html', {
        'ilanlar': ilanlar,
        'favori_id_seti': _favori_id_seti(request),
    })


# ------------------------------------------------------------------
# Satıcı profili
# ------------------------------------------------------------------

def satici_profili(request, username):
    satici = get_object_or_404(User, username=username)
    ilanlar = Ilan.objects.filter(satici=satici, aktif=True).select_related('kategori', 'sehir', 'ilce')
    toplam_ilan_sayisi = Ilan.objects.filter(satici=satici).count()
    return render(request, 'ilanlar/satici_profili.html', {
        'satici': satici,
        'ilanlar': ilanlar,
        'toplam_ilan_sayisi': toplam_ilan_sayisi,
        'favori_id_seti': _favori_id_seti(request),
    })


# ------------------------------------------------------------------
# İlan şikâyet / bildirme
# ------------------------------------------------------------------

@login_required
def ilan_bildir(request, pk):
    ilan = get_object_or_404(Ilan, pk=pk)
    if request.method == 'POST':
        form = SikayetFormu(request.POST)
        if form.is_valid():
            sikayet = form.save(commit=False)
            sikayet.ilan = ilan
            sikayet.bildiren = request.user
            sikayet.save()
            messages.success(request, "Bildiriminiz alındı, incelenecektir. İlginiz için teşekkür ederiz.")
            return redirect('ilan_detay', pk=ilan.pk)
    else:
        form = SikayetFormu()
    return render(request, 'ilanlar/ilan_bildir.html', {'form': form, 'ilan': ilan})
