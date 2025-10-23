@echo off
chcp 65001 >nul
cls
setlocal EnableDelayedExpansion
title Albion Parser - Auto Update & Generate

:: === Основні змінні ===
set "PYTHON=python"
set "ROOT=%~dp0"
set "SCRIPTS=%ROOT%scripts"
set "LOGDIR=%ROOT%logs"
set "LOGFILE=%LOGDIR%\%DATE:~6,4%-%DATE:~3,2%-%DATE:~0,2%.log"

if not exist "%LOGDIR%" mkdir "%LOGDIR%"

echo ==================================================>>"%LOGFILE%"
echo [START] Albion Parser Auto Update  %DATE% %TIME%>>"%LOGFILE%"
echo ==================================================
echo.
echo [Albion Parser] Старт перевірки файлів...
echo.

:: === Перевірка необхідних файлів ===
if not exist "%ROOT%bundles_full.json" (
    echo [ERR] bundles_full.json не знайдено!
    echo [ERR] bundles_full.json не знайдено!>>"%LOGFILE%"
    pause
    exit /b
)
if not exist "%ROOT%priceindex.csv" (
    echo [ERR] priceindex.csv не знайдено — спочатку виконай парсер цін!
    echo [ERR] priceindex.csv не знайдено.>>"%LOGFILE%"
    pause
    exit /b
)

:: === Крок 1: Оновлення цін ===
echo [1/3] Оновлення цін...
echo [1/3] Оновлення цін...>>"%LOGFILE%"
%PYTHON% "%SCRIPTS%\fetch_priceindex.py" --server eu >>"%LOGFILE%" 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERR] Помилка під час оновлення priceindex!
    echo [ERR] fetch_priceindex.py завершився з помилкою.>>"%LOGFILE%"
    pause
    exit /b
)
:: === Крок 2: Фільтрація даних ===
echo [2/3] Фільтрація цін у items_prices_filtered.csv...
echo [2/3] Фільтрація цін...>>"%LOGFILE%"
%PYTHON% "%SCRIPTS%\filter_prices.py" ^
    --in "%ROOT%priceindex.csv" ^
    --out "%ROOT%items_prices_filtered.csv" >>"%LOGFILE%" 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERR] Помилка фільтрації!
    echo [ERR] filter_prices.py завершився з помилкою.>>"%LOGFILE%"
    pause
    exit /b
)


:: === Крок 3: Генерація HTML і Excel ===
echo [3/3] Генерація HTML і Excel...
echo [3/3] Генерація HTML...>>"%LOGFILE%"
%PYTHON% "%SCRIPTS%\generate_html_final.py" >>"%LOGFILE%" 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [ERR] Помилка генерації HTML!
    echo [ERR] generate_html_final.py завершився з помилкою.>>"%LOGFILE%"
    pause
    exit /b
)

echo ==================================================>>"%LOGFILE%"
echo [DONE] Завершено %DATE% %TIME%>>"%LOGFILE%"
echo ==================================================
echo.
echo ✅ Всі операції завершено успішно!
echo Логи збережено у %LOGFILE%
echo.
pause
exit /b
