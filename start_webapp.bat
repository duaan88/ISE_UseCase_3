@echo off
rem ---------------------------------------------------------------------------------------------
rem Startet den Gespraechstrainer (Web-Frontend) per Doppelklick (Autor: Lucas (A)).
rem   1. prueft Python und Node.js, installiert fehlende Pakete beim ersten Start
rem   2. startet die HTTP-Schicht api_v03 (Port 8000) und das Frontend (Port 5173) in eigenen Fenstern
rem   3. oeffnet den Browser, sobald das Frontend antwortet
rem Laeuft Backend oder Frontend schon (z. B. zweiter Doppelklick), wird nichts doppelt gestartet.
rem Mit BLABLADOR_API_KEY (oder GROQ_API_KEY) in der Umgebung antwortet das echte Modell;
rem ohne Key antwortet der Kunde lokal mit Beispieltexten, das Feedback ist dann nicht verfuegbar.
rem Beenden: die beiden Fenster "Backend" und "Frontend" schliessen.
rem ---------------------------------------------------------------------------------------------
setlocal
chcp 65001 >nul
cd /d "%~dp0"

where python >nul 2>&1 || (echo Python wurde nicht gefunden. Bitte Python 3.10+ installieren. & pause & exit /b 1)
where npm >nul 2>&1 || (echo Node.js/npm wurde nicht gefunden. Bitte Node.js installieren. & pause & exit /b 1)

rem Python-Pakete der HTTP-Schicht nur installieren, wenn sie fehlen.
python -c "import fastapi, uvicorn" >nul 2>&1 || (
  echo Installiere Python-Pakete ...
  python -m pip install -r ISE_Telefontraining_B\requirements.txt || (pause & exit /b 1)
)

rem Frontend-Pakete beim ersten Start installieren.
if not exist "frontend\node_modules" (
  echo Installiere Frontend-Pakete ...
  call npm --prefix frontend install || (pause & exit /b 1)
)

rem Modus: echtes Modell, wenn ein Key gesetzt ist; sonst lokaler Beispielkunde.
set "LOCAL=1"
if defined BLABLADOR_API_KEY set "LOCAL="
if defined GROQ_API_KEY set "LOCAL="
rem Nur Groq-Key vorhanden: Anbieter ausdruecklich auf Groq stellen (Standard ist Blablador).
if not defined BLABLADOR_API_KEY if defined GROQ_API_KEY if not defined ISE_LLM_PROVIDER set "ISE_LLM_PROVIDER=groq"
rem Backend nur starten, wenn auf Port 8000 noch keins antwortet.
curl -s -o nul -m 3 http://127.0.0.1:8000/api/v03/options && (
  echo Backend laeuft bereits auf Port 8000.
  goto :frontend
)
if defined LOCAL (
  echo Kein Modell-Key gefunden: Kunde antwortet lokal, Feedback nicht verfuegbar.
  start "Backend" /d "%~dp0ISE_Telefontraining_B" cmd /k "set API_LOCAL_CUSTOMER=1&& python -m uvicorn api_v03:app --port 8000"
) else (
  echo Modell-Key gefunden: Kunde und Feedback ueber das Sprachmodell.
  start "Backend" /d "%~dp0ISE_Telefontraining_B" cmd /k "python -m uvicorn api_v03:app --port 8000"
)

:frontend
rem Frontend nur starten, wenn auf Port 5173 noch keins antwortet.
curl -s -o nul -m 3 http://localhost:5173 && (
  echo Frontend laeuft bereits auf Port 5173.
  goto :offen
)
start "Frontend" /d "%~dp0frontend" cmd /k "npm run dev"

rem Warten, bis das Frontend erreichbar ist (hoechstens ca. 60 s), dann Browser oeffnen.
echo Warte auf das Frontend ...
for /l %%i in (1,1,60) do (
  curl -s -o nul http://localhost:5173 && goto :offen
  timeout /t 1 /nobreak >nul
)
echo Das Frontend antwortet nicht. Bitte das Fenster "Frontend" pruefen.
pause
exit /b 1

:offen
start "" http://localhost:5173
exit /b 0
