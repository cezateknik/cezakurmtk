# Ceza KurMat'ik

Python + PySide6 tabanlı ceza hesaplama ve hüküm metni oluşturma uygulaması.

## Özellikler

- Suç türüne göre form bazlı ceza hesaplama
- Hüküm metni üretimi ve düzenleme
- Temp klasöre UDF dışa aktarma (`content.xml` tabanlı)

## Çalıştırma

```bash
pip install -r requirements.txt
python main.py
```

## Paketleme

PySide6 tabanli dagitim icin temel `PyInstaller` hazirligi projeye eklendi.

```powershell
./build_release.ps1
```

Spec dosyasi:

- `CezaKurMatik.spec`

Paketleme sonrasi hizli manuel kontrol icin:

- `SMOKE_TEST_CHECKLIST.md`

## Lisans ve Üçüncü Taraf Notları

- Üçüncü taraf bağımlılık ve interoperability notları için:
  - `THIRD_PARTY.md`
- UDF dönüştürme modülü (`udf_exporter.py`) proje içinde özgün olarak yazılmıştır.
- UDF XML alan adları ve şema öznitelikleri format uyumluluğu gereğidir.



