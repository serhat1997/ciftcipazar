from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.anasayfa, name='anasayfa'),
    path('ilan/<int:pk>/', views.ilan_detay, name='ilan_detay'),
    path('ilan/yeni/', views.ilan_olustur, name='ilan_olustur'),
    path('ilan/<int:pk>/duzenle/', views.ilan_duzenle, name='ilan_duzenle'),
    path('ilan/<int:pk>/sil/', views.ilan_sil, name='ilan_sil'),
    path('ilan/<int:pk>/bildir/', views.ilan_bildir, name='ilan_bildir'),
    path('ilan/<int:pk>/favori/', views.favori_degistir, name='favori_degistir'),
    path('fotograf/<int:pk>/sil/', views.ilan_fotograf_sil, name='ilan_fotograf_sil'),
    path('ilanlarim/', views.ilanlarim, name='ilanlarim'),
    path('favorilerim/', views.favorilerim, name='favorilerim'),
    path('saticiler/<str:username>/', views.satici_profili, name='satici_profili'),

    # Üyelik
    path('kayit/', views.kayit_ol, name='kayit'),
    path('giris/', views.GirisView.as_view(), name='giris'),
    path('cikis/', auth_views.LogoutView.as_view(), name='cikis'),
    path('eposta-dogrula/<uidb64>/<token>/', views.eposta_dogrula, name='eposta_dogrula'),
    path('dogrulama-tekrar-gonder/', views.dogrulama_tekrar_gonder, name='dogrulama_tekrar_gonder'),

    # Şifremi unuttum (Django'nun hazır view'ları, Türkçe şablonlarla)
    path('sifre-sifirla/', auth_views.PasswordResetView.as_view(
        template_name='ilanlar/sifre_sifirla.html',
        email_template_name='ilanlar/eposta/sifre_sifirla_eposta.txt',
        subject_template_name='ilanlar/eposta/sifre_sifirla_konu.txt',
    ), name='password_reset'),
    path('sifre-sifirla/gonderildi/', auth_views.PasswordResetDoneView.as_view(
        template_name='ilanlar/sifre_sifirla_gonderildi.html',
    ), name='password_reset_done'),
    path('sifre-sifirla/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='ilanlar/sifre_sifirla_onayla.html',
    ), name='password_reset_confirm'),
    path('sifre-sifirla/tamamlandi/', auth_views.PasswordResetCompleteView.as_view(
        template_name='ilanlar/sifre_sifirla_tamamlandi.html',
    ), name='password_reset_complete'),

    path('ajax/ilceler/', views.ilceler_json, name='ilceler_json'),
    path('kvkk/', views.kvkk, name='kvkk'),
]
