$ErrorActionPreference = "Stop"

Set-Location -LiteralPath $PSScriptRoot

python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Bagimliliklar yuklenemedi; derleme durduruldu." }
python -m pip install pyinstaller
if ($LASTEXITCODE -ne 0) { throw "PyInstaller yuklenemedi; derleme durduruldu." }
python -m PyInstaller --noconfirm --clean "CezaKurMatik.spec"
if ($LASTEXITCODE -ne 0) { throw "Derleme basarisiz oldu." }

Write-Host ""
Write-Host "Paketleme tamamlandi."
Write-Host "Cikti klasoru: $PSScriptRoot\\dist\\CezaKurMatik"
