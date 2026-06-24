# Çiftçi Pazarı

Sebze/meyve üreticilerinin ürünlerini ilan verebildiği, alıcıların bu ilanları
kategori, şehir/ilçe ve fiyat aralığına göre filtreleyip satıcıyla doğrudan
iletişime geçtiği bir Django projesi (Sahibinden.com mantığı: site sadece
ilanı gösterir, alışveriş taraflar arasında gerçekleşir).

## Özellikler

- Üye ol / giriş yap — **kayıt sonrası e-posta doğrulama zorunlu** (doğrulanmayan
  hesap giriş yapamaz), kayıt sırasında telefon numarası + KVKK onayı alınır
- **Şifremi unuttum** — e-posta ile şifre sıfırlama akışı (Django'nun hazır
  sistemi, Türkçe şablonlarla)
- İlan ver / düzenle / sil / "İlanlarım" sayfası
- **İlan verirken listede olmayan bir ürün için kendi kategorini ekleyebilirsin**
  (aynı isim büyük/küçük harf farkıyla tekrar oluşturulmaz)
- **Kapak fotoğrafı zorunlu** — fotoğrafsız ilan yayınlanamaz (güven için)
- Kategori, şehir, ilçe, min/max fiyat ile filtreleme + metin arama + hızlı kategori çipleri
- **Sıralama seçenekleri**: en yeni / fiyat artan / fiyat azalan
- Şehir seçilince ilçelerin AJAX ile otomatik dolması
- İlan fotoğrafı yükleme (1 kapak fotoğrafı + en fazla 6 ek galeri fotoğrafı)
- **Favorilere ekleme** — ilan kartlarındaki kalp ikonuyla, "Favorilerim" sayfasından takip
- **Satıcı profil sayfası** — satıcının üyelik tarihi, toplam/aktif ilan sayısı ve aktif ilanları
- **İlan şikâyet/bildirme** — giriş yapmış kullanıcılar uygunsuz/sahte ilanları bildirebilir (admin panelinden yönetilir)
- **Görüntülenme sayacı** — ilan sahibi hariç her ziyaretle artar, detay sayfasında gösterilir
- Giriş yapan kullanıcılar ilan detayında satıcının telefon numarasını görür
- Django admin panelinden kategori/şehir/ilçe/şikâyet/favori yönetimi
- **Türkiye'nin tüm 81 il / 973 ilçesi** hazır gelir (`ornek_veri` komutuyla yüklenir)
- **Hasat tarihi geçen ilanlar otomatik pasife alınır** (her anasayfa ziyaretinde
  kontrol edilir; ayrıca `ilanlari_pasifle` komutuyla zamanlanmış görev olarak
  da çalıştırılabilir — bkz. aşağıda)
- **Sayfalama**: anasayfada ilanlar 12'şer gösterilir, filtreler sayfa
  değişince korunur
- **KVKK Aydınlatma Metni** sayfası (`/kvkk/`) ve kayıt sırasında onay kutusu
- **Giriş/üye olma formlarında hız sınırlaması** (dakikada 10 deneme) — kaba
  kuvvet (brute-force) saldırılarına karşı koruma
- **Production-hazır güvenlik ayarları**: `SECRET_KEY`, `DEBUG`,
  `ALLOWED_HOSTS` artık `.env` dosyasından okunuyor; `DEBUG=False`
  yapıldığında HTTPS/HSTS/güvenli çerez ayarları otomatik devreye girer

## E-posta Doğrulama Nasıl Çalışır?

Geliştirme ortamında (varsayılan ayarlarla) e-postalar gerçekten gönderilmez,
**terminale yazdırılır**. Bir kullanıcı üye olduğunda, `runserver`'ın
çalıştığı terminalde şöyle bir çıktı görürsün:

```
Content-Type: text/plain; charset="utf-8"
Subject: Çiftçi Pazarı — E-posta Adresinizi Doğrulayın
...
http://127.0.0.1:8000/eposta-dogrula/MQ/xxxxx-xxxxxxxxxxxxxxxxxxxxxxxxxxxx/
```

Bu bağlantıyı tarayıcına yapıştırarak hesabı aktifleştirebilirsin. Şifremi
unuttum akışı da aynı şekilde çalışır. Canlıya alırken `.env` dosyasına
gerçek bir SMTP servisi tanımlaman gerekir (örnekler `.env.example` içinde).

## Ortam Değişkenleri (.env)

Proje artık hassas ayarları kod içinde değil, bir `.env` dosyasında tutuyor.

1. `.env.example` dosyasını `.env` olarak kopyala
2. Gerçek bir `SECRET_KEY` üret:
   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```
   çıkan değeri `.env` içindeki `DJANGO_SECRET_KEY=` satırına yapıştır
3. Geliştirme yaparken `DJANGO_DEBUG=True` bırakabilirsin; **siteyi canlıya
   alırken `DJANGO_DEBUG=False` yap** ve `DJANGO_ALLOWED_HOSTS` içine gerçek
   alan adını yaz (örn. `ciftcipazari.com,www.ciftcipazari.com`)

⚠️ `DEBUG=False` yaptığında site otomatik olarak HTTPS yönlendirmesi ve
güvenli çerezler bekler. Bu ayarları sadece site **gerçek bir SSL
sertifikasıyla (https://)** sunuluyorsa aktif et; aksi halde giriş
yapamayabilirsin. Hazır olup olmadığını şu komutla kontrol edebilirsin:
```bash
python manage.py check --deploy
```

## Hasat Tarihi Geçen İlanları Otomatik Pasifleştirme

Bu özellik anasayfa her açıldığında otomatik çalışır, ek bir kurulum gerekmez.
Ancak siteyi canlıya aldığında, trafik az olduğu saatlerde de güncel kalması
için ayrıca zamanlanmış bir görev kurmak isteyebilirsin:

**Linux/Mac (cron) — her gece 00:05'te çalıştırır:**
```bash
5 0 * * * cd /proje/yolu/ciftcipazar && /proje/yolu/venv/bin/python manage.py ilanlari_pasifle
```
(`crontab -e` ile düzenlenir.)

**Windows (Görev Zamanlayıcı / Task Scheduler):**
1. "Görev Zamanlayıcı"yı aç → "Temel Görev Oluştur"
2. Tetikleyici: Her gün, istediğin saat
3. Eylem: Program başlat
   - Program: `venv\Scripts\python.exe` (tam yolu yaz)
   - Bağımsız değişkenler: `manage.py ilanlari_pasifle`
   - Başlangıç konumu: proje klasörünün tam yolu

## Visual Studio Code'da Kurulum (Windows/Mac/Linux)

1. Bu klasörü VS Code ile açın (`File > Open Folder`).
2. Terminal açın (`Ctrl+`` `) ve sanal ortam oluşturun:
   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Mac/Linux:
   source venv/bin/activate
   ```
3. Paketleri kurun:
   ```bash
   pip install -r requirements.txt
   ```
4. `.env.example` dosyasını `.env` olarak kopyalayın (yukarıdaki "Ortam
   Değişkenleri" bölümüne bakın — geliştirme için varsayılan değerler de
   çalışır, sadece `DJANGO_SECRET_KEY` boş kalmasın).
5. Veritabanını oluşturun:
   ```bash
   python manage.py migrate
   ```
6. Başlangıç verisini (20 kategori + Türkiye'nin tüm il/ilçeleri) yükleyin:
   ```bash
   python manage.py ornek_veri
   ```
7. Admin paneli için yönetici hesabı oluşturun:
   ```bash
   python manage.py createsuperuser
   ```
8. Sunucuyu başlatın:
   ```bash
   python manage.py runserver
   ```
9. Tarayıcıda açın: http://127.0.0.1:8000/
   Admin paneli: http://127.0.0.1:8000/admin/

## Proje Yapısı

```
ciftcipazar/
├── .env.example         # Ortam değişkenleri şablonu (.env olarak kopyala)
├── ciftcipazar/          # Proje ayarları (settings.py, urls.py)
└── ilanlar/               # Ana uygulama
    ├── models.py          # Kategori, Sehir, Ilce, Profil, Ilan, IlanFotograf
    ├── views.py           # Sayfa mantığı (sayfalama, rate limit dahil)
    ├── forms.py           # Kayıt (KVKK onaylı), ilan, filtre formları
    ├── urls.py            # Sayfa adresleri
    ├── admin.py           # Admin panel ayarları
    ├── templates/         # HTML şablonları
    ├── static/            # CSS dosyası
    └── management/commands/
        ├── ornek_veri.py          # Başlangıç verisi
        ├── tum_il_ilce_yukle.py   # Türkiye il/ilçe verisi
        └── ilanlari_pasifle.py    # Süresi geçen ilanları pasifleştirir
```

## Tamamlanan ve Kalan Geliştirme Maddeleri

Profesyonel inceleme sonrası belirlenen maddelerden tamamlananlar:

- [x] KVKK Aydınlatma Metni + kayıtta onay kutusu
- [x] Production güvenlik ayarları (`.env`, `DEBUG`, `SECRET_KEY`, HTTPS başlıkları)
- [x] Giriş/kayıt formlarında hız sınırlaması (rate limiting)
- [x] Sayfalama
- [x] E-posta doğrulama (hesap doğrulanana kadar giriş yapılamaz)
- [x] Şifremi unuttum
- [x] Sıralama seçenekleri (en yeni / fiyat artan / fiyat azalan)
- [x] Favorilere ekleme
- [x] Satıcı profil sayfası
- [x] İlan şikâyet/bildirme
- [x] Görüntülenme sayacı
- [x] Kapak fotoğrafını zorunlu yapma

Henüz yapılmayan, sıradaki öneriler:

- [ ] PostgreSQL'e geçiş (SQLite sadece geliştirme için uygundur)
- [ ] Medya/statik dosyalar için bulut depolama (S3 vb.)
- [ ] Görsel optimizasyonu (yüklenen fotoğrafları otomatik küçültme)
- [ ] SEO: meta description, Open Graph etiketleri
- [ ] Otomatik testler (`tests.py`)
- [ ] Site içi mesajlaşma (şu an iletişim telefonla)
- [ ] Harita/konum tabanlı arama (GPS koordinatı + harita gösterimi)

## Önemli Not (Güvenlik)

`.env` dosyanı **asla** git'e ekleme veya kimseyle paylaşma — içinde gizli
anahtarın var. `.gitignore` dosyasında zaten hariç tutuldu. Siteyi canlıya
almadan önce yukarıdaki "Ortam Değişkenleri" bölümünü uygula ve
`python manage.py check --deploy` komutunun temiz çıktı verdiğinden emin ol.
SQLite yerine PostgreSQL gibi üretim veritabanı kullanılması da önerilir.
