from django.contrib import admin
from .models import Kategori, Sehir, Ilce, Profil, Ilan, IlanFotograf, Favori, Sikayet


@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    search_fields = ['ad']


class IlceInline(admin.TabularInline):
    model = Ilce
    extra = 1


@admin.register(Sehir)
class SehirAdmin(admin.ModelAdmin):
    search_fields = ['ad']
    inlines = [IlceInline]


@admin.register(Ilce)
class IlceAdmin(admin.ModelAdmin):
    list_display = ['ad', 'sehir']
    list_filter = ['sehir']
    search_fields = ['ad']


@admin.register(Profil)
class ProfilAdmin(admin.ModelAdmin):
    list_display = ['user', 'telefon']


class IlanFotografInline(admin.TabularInline):
    model = IlanFotograf
    extra = 1


@admin.register(Ilan)
class IlanAdmin(admin.ModelAdmin):
    list_display = ['baslik', 'satici', 'kategori', 'sehir', 'ilce', 'fiyat', 'birim',
                     'hasat_tarihi', 'goruntulenme_sayisi', 'aktif']
    list_filter = ['kategori', 'sehir', 'aktif']
    search_fields = ['baslik', 'satici__username']
    list_editable = ['aktif']
    readonly_fields = ['goruntulenme_sayisi']
    inlines = [IlanFotografInline]


@admin.register(Favori)
class FavoriAdmin(admin.ModelAdmin):
    list_display = ['kullanici', 'ilan', 'eklenme_tarihi']
    search_fields = ['kullanici__username', 'ilan__baslik']


@admin.register(Sikayet)
class SikayetAdmin(admin.ModelAdmin):
    list_display = ['ilan', 'sebep', 'bildiren', 'olusturulma_tarihi', 'cozuldu']
    list_filter = ['sebep', 'cozuldu']
    list_editable = ['cozuldu']
    search_fields = ['ilan__baslik', 'bildiren__username']
