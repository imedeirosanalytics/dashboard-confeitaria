@echo off
chcp 65001 >nul
title Dashboard Doce Lume
cd /d "%~dp0"
set LOG=%~dp0log_instalacao.txt
echo ==== Inicio: %date% %time% ==== > "%LOG%"

echo.
echo  Dashboard Doce Lume - preparando...
echo.

rem 1. Descobre qual comando do Python existe neste computador
set PY=
py -3 --version >nul 2>&1 && set PY=py -3
if "%PY%"=="" python --version >nul 2>&1 && set PY=python
if "%PY%"=="" if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if "%PY%"=="" (
    echo PYTHON_NAO_ENCONTRADO >> "%LOG%"
    echo  [!] O Python nao foi encontrado neste computador.
    echo      Instale em https://www.python.org/downloads/ e marque "Add Python to PATH".
    echo      Depois, rode este arquivo de novo.
    pause
    exit /b 1
)
%PY% --version >> "%LOG%" 2>&1
git --version >> "%LOG%" 2>&1 || echo GIT_NAO_ENCONTRADO >> "%LOG%"

rem 2. Instala as bibliotecas (so demora na primeira vez)
echo  Instalando as bibliotecas (na primeira vez leva alguns minutos)...
%PY% -m pip install -r requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 (
    echo PIP_FALHOU >> "%LOG%"
    echo  [!] Nao consegui instalar as bibliotecas. Veja o arquivo log_instalacao.txt
    pause
    exit /b 1
)
echo PIP_OK >> "%LOG%"

rem 3. Abre o dashboard no navegador
echo.
echo  Abrindo o dashboard no navegador: http://localhost:8501
echo  Para fechar o dashboard, feche esta janela.
echo.
echo STREAMLIT_INICIANDO >> "%LOG%"
rem Abre o navegador alguns segundos depois, quando o servidor ja estiver de pe
start "" cmd /c "timeout /t 8 >nul & start http://localhost:8501"
%PY% -m streamlit run app.py --server.headless true --browser.gatherUsageStats false
pause
