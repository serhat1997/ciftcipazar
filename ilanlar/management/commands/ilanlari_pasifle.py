from django.core.management.base import BaseCommand
from ilanlar.models import Ilan


class Command(BaseCommand):
    help = "Hasat tarihi geçmiş, hâlâ aktif olan ilanları otomatik olarak pasife alır."

    def handle(self, *args, **options):
        sayi = Ilan.suresi_gecenleri_pasifle()
        if sayi:
            self.stdout.write(self.style.SUCCESS(f"{sayi} ilan, hasat tarihi geçtiği için pasife alındı."))
        else:
            self.stdout.write("Pasife alınacak ilan yok.")
