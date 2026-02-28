@echo off
echo Inizio procedura di Build...

:: Rimuovi vecchie cartelle di build per evitare conflitti
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

:: Esegui PyInstaller
python -m PyInstaller --noconsole --onefile ^
--add-data "gui;gui" ^
--add-data "src;src" ^
--add-data "resources;resources" ^
--icon="./resources/icons/bootIt_uc.ico" ^
main.py

echo.
echo Build completata! Controlla la cartella 'dist'.
pause