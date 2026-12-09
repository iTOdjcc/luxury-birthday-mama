@echo off
chcp 65001 >nul
title Деплой на GitHub Pages

echo --------------------------------------------------
echo  Деплой luxury-birthday-mama на GitHub
echo --------------------------------------------------
echo.

:: Проверка наличия git
where git >nul 2>&1
if errorlevel 1 (
    echo [ОШИБКА] Git не найден в системе.
    echo.
    echo Пожалуйста, установи Git с сайта: https://git-scm.com/
    echo После установки перезапусти терминал и снова запусти этот файл.
    echo.
    pause
    exit /b 1
)

echo [OK] Git найден.
echo.

cd /d "%~dp0"

echo Инициализация репозитория...
git init >nul 2>&1

echo Добавление всех файлов...
git add . >nul 2>&1

echo Создание коммита...
git commit -m "Deploy luxury birthday site" >nul 2>&1

if errorlevel 1 (
    echo [ВНИМАНИЕ] Коммит не создан (возможно, нет изменений или не настроен имя/email).
    echo.
)

echo Настройка удалённого репозитория...
git remote remove origin >nul 2>&1
git remote add origin https://github.com/iTOdjcc/luxury-birthday-mama.git >nul 2>&1

echo Переключение на ветку main...
git branch -M main >nul 2>&1

echo.
echo ====================================================
echo  ВАЖНО: Сейчас откроется окно для входа в GitHub.
echo  Введи свой логин и пароль (или токен доступа).
echo ====================================================
echo.

echo Отправка на GitHub...
git push -u origin main

if errorlevel 1 (
    echo.
    echo [ОШИБКА] Не удалось отправить на GitHub.
    echo Проверь логин/пароль и подключение к интернету.
    echo.
    pause
    exit /b 1
)

echo.
echo --------------------------------------------------
echo  ГОТОВО! Сайт загружен на GitHub.
echo --------------------------------------------------
echo.
echo Теперь зайди в репозиторий на GitHub:
echo   https://github.com/iTOdjcc/luxury-birthday-mama
echo.
echo Перейди в Settings -> Pages, выбери ветку main,
echo и через 1-2 минуты сайт будет доступен по адресу:
echo   https://itodjcc.github.io/luxury-birthday-mama/
echo.
echo Ссылку можно прислать маме - она откроется из любой сети.
echo.
pause
