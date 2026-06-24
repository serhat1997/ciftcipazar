from django.core.management import call_command
from django.core.management.base import BaseCommand
from ilanlar.models import Kategori


KATEGORILER = [
    "Çilek", "Domates", "Salatalık", "Biber", "Patlıcan", "Elma", "Armut",
    "Üzüm", "Karpuz", "Kavun", "Şeftali", "Kiraz", "Vişne", "Portakal",
    "Mandalina", "Limon", "Patates", "Soğan", "Havuç", "Lahana",
]


class Command(BaseCommand):
    help = "Başlangıç verisi yükler: kategoriler + Türkiye'nin tüm il/ilçeleri."

    def handle(self, *args, **options):
        olusturulan_kategori = 0
        for ad in KATEGORILER:
            _, created = Kategori.objects.get_or_create(ad=ad)
            olusturulan_kategori += int(created)

        self.stdout.write(self.style.SUCCESS(
            f"{olusturulan_kategori} yeni kategori eklendi (toplam {len(KATEGORILER)} kategori kontrol edildi)."
        ))

        self.stdout.write("Türkiye'nin tüm il/ilçeleri yükleniyor...")
        call_command("tum_il_ilce_yukle")
