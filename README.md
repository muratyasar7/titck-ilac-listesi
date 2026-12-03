# TİTCK ilaç listesi (barkod → ürün adı)

TİTCK'nin kamuya açık iki listesinden haftada iki kez otomatik üretilen barkod → ürün adı listesi:

- [Ruhsatlı Beşeri Tıbbi Ürünler Listesi](https://www.titck.gov.tr/dinamikmodul/85) (her cuma)
- [SKRS E-Reçete İlaç ve Diğer Farmasötik Ürünler Listesi](https://www.titck.gov.tr/dinamikmodul/43) (her salı, aktif + pasif)

## Dosyalar

| Dosya | İçerik |
|---|---|
| `names.json` | `{ "08699508010752": "ONADRON 0.75 MG TABLET, 100 TABLET", … }`. Anahtar 14 haneye sıfırla tamamlanmış GTIN (karekoddaki GTIN ve kutudaki 13 haneli barkod aynı anahtara düşer). Kontrol hanesi tutmayan kodlar yok. İki listede de olan üründe ruhsatlı listedeki ad. |
| `version.txt` | Kaynak listelerin tarihleri (`20261127-20261201`). Önce bunu okuyun; değişmediyse `names.json`'u yeniden indirmeye gerek yok. |

Ham adres: `https://raw.githubusercontent.com/muratyasar7/titck-ilac-listesi/main/names.json`

## Nasıl üretiliyor

`build.py` TİTCK sayfalarındaki en yeni XLSX'i indirip birleştiriyor; GitHub Actions (`.github/workflows/guncelle.yml`) çarşamba ve cumartesi çalıştırıp değiştiyse commit ediyor. 20 binden az ürün çıkarsa (yarım indirme, sayfa yapısı değişti) yayımlamıyor.

Bu resmi bir TİTCK hizmeti değildir; veri TİTCK'nin yayımladığı listelerdir, doğruluğu için kaynağa bakın.

## Lisans

Kod MIT. Veri TİTCK'nin kamuya açık listelerinden alınmıştır.
