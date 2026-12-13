# Üçüncü Taraf Bildirimleri

Bu uygulama üçüncü taraf yazılım bileşenleri kullanır.

## PySide6 / Qt

- Bu uygulama masaüstü arayüz katmanında `PySide6 / Qt for Python` kullanır.
- Uygulamanın kendi kaynak kodu ile `Qt / PySide6` kaynak kodu aynı şey değildir.
- `Qt / PySide6` lisans ve kaynak kod bilgilerine aşağıdaki resmi bağlantılardan erişilebilir:
  - Qt lisanslama: https://doc.qt.io/qt-6/licensing.html
  - Qt LGPL yükümlülükleri: https://www.qt.io/development/open-source-lgpl-obligations
  - Qt for Python / PySide6 belgeleri: https://doc.qt.io/qtforpython-6/
  - PySide6 kaynak kod deposu: https://code.qt.io/cgit/pyside/pyside-setup.git/

## Yerel Lisans Dosyaları

- `LGPL-3.0.txt`
  - Bu dağıtıma eklenmiş GNU Lesser General Public License v3 lisans metnidir.
- `GPL-3.0.txt`
  - GNU General Public License v3 lisans metnidir.

## Kaynak Sürümleri

- `CezaKurMatik-LGPL.exe` için derleme ortamında PySide6 ve Shiboken6 6.11.0 kullanılmıştır; EXE içindeki Qt Core sürümü 6.11.0'dır. Başka derlemelerin sürümleri ayrıca doğrulanmalıdır.
- Qt 6.11.0 resmî kaynak arşivi: https://download.qt.io/archive/qt/6.11/6.11.0/single/
- PySide6 ve Shiboken6 6.11.0 resmî kaynak arşivi: https://download.qt.io/official_releases/QtForPython/pyside6/PySide6-6.11.0-src/
- Dağıtıcı tarafından yayımlanan Qt 6.11.0 kaynak arşivi: https://github.com/cezateknik/cezakurmtk/releases/download/qt-pyside-6.11.0-kaynak/qt-everywhere-src-6.11.0.tar.xz
- Dağıtıcı tarafından yayımlanan PySide6 ve Shiboken6 6.11.0 kaynak arşivi: https://github.com/cezateknik/cezakurmtk/releases/download/qt-pyside-6.11.0-kaynak/pyside-setup-everywhere-src-6.11.0.tar.xz
- Bu bağlantılar 6.11.0 sürümleri içindir; başka sürüm içeren dağıtımların kaynakları ayrıca sağlanmalıdır.

## Çevrim İçi Erişim Bağlantıları

- Depo ana adresi:
  - https://github.com/cezateknik/cezakurmtk/tree/main
- `THIRD_PARTY.md` çevrim içi bağlantısı:
  - https://github.com/cezateknik/cezakurmtk/blob/main/THIRD_PARTY.md
- `LGPL-3.0.txt` çevrim içi bağlantısı:
  - https://github.com/cezateknik/cezakurmtk/blob/main/LGPL-3.0.txt

## Birlikte Çalışabilirlik Notları

- UDF dosya yapısı uyumluluğu; `template`, `content`, `elements`, `paragraph` ve stil alanları gibi standart UDF XML alanları okunup yazılarak sağlanır.
- UDF ekosistemindeki herkese açık örnekler ve kaynaklar, formatı kavramsal olarak anlamak için incelenebilir; ancak bu projedeki Python uygulaması özgündür.

## Gömülü Üçüncü Taraf Kaynak Kod Bulunmaması

- Bu notun hazırlandığı tarih itibarıyla UDF dışa aktarma için depoya kopyalanmış herhangi bir üçüncü taraf kaynak dosya eklenmemiştir.
- İleride kopyalanmış ya da uyarlanmış üçüncü taraf kod eklenirse, ilgili kaynak ve lisans bilgisi bu dosyaya ayrıca yazılmalıdır.
