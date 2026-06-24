import json
from pathlib import Path

from django.core.management.base import BaseCommand
from django.db import transaction

from ilanlar.models import Sehir, Ilce

VERI_DOSYASI = Path(__file__).resolve().parent.parent.parent / "data" / "turkiye_il_ilce.json"


class Command(BaseCommand):
    help = "Türkiye'nin 81 ilini ve tüm ilçelerini (973 ilçe) veritabanına yükler."

    def handle(self, *args, **options):
        if not VERI_DOSYASI.exists():
            self.stderr.write(self.style.ERROR(f"Veri dosyası bulunamadı: {VERI_DOSYASI}"))
            return

        with open(VERI_DOSYASI, encoding="utf-8") as f:
            veri = json.load(f)

        iller = veri["iller"]          # plaka koduna göre sıralı 81 il adı (index 0 = plaka 1)
        ilceler = veri["ilceler"]      # [[il_plaka_kodu, ilce_adi], ...]

        sehir_eslesme = {}  # plaka_kodu -> Sehir nesnesi
        olusturulan_sehir = 0

        with transaction.atomic():
            for plaka_kodu, il_adi in enumerate(iller, start=1):
                sehir, created = Sehir.objects.get_or_create(ad=il_adi)
                sehir_eslesme[plaka_kodu] = sehir
                olusturulan_sehir += int(created)

            olusturulan_ilce = 0
            for plaka_kodu, ilce_adi in ilceler:
                sehir = sehir_eslesme.get(plaka_kodu)
                if not sehir:
                    continue
                _, created = Ilce.objects.get_or_create(sehir=sehir, ad=ilce_adi)
                olusturulan_ilce += int(created)

        self.stdout.write(self.style.SUCCESS(
            f"Tamamlandı: {len(iller)} il kontrol edildi ({olusturulan_sehir} yeni), "
            f"{len(ilceler)} ilçe kontrol edildi ({olusturulan_ilce} yeni)."
        ))
