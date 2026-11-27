# Builds a single-file Windows executable into dist\AramaAlgoritmalari.exe.
# Run from the project folder:  powershell -ExecutionPolicy Bypass -File build_exe.ps1

$ErrorActionPreference = "Stop"

# romania.json is bundled; core/paths.py finds it inside the exe via sys._MEIPASS.
& .venv\Scripts\python -m PyInstaller `
    --noconfirm --clean `
    --onefile --windowed `
    --name AramaAlgoritmalari `
    --add-data "data;data" `
    main.py

Write-Host "Hazir: dist\AramaAlgoritmalari.exe"
