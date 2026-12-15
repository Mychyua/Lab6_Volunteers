@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe py -m venv .venv
set "PYTHON=.venv\Scripts\python.exe"
%PYTHON% -m pip install --disable-pip-version-check -r requirements.txt || goto error
%PYTHON% manage.py migrate || goto error
%PYTHON% manage.py shell -c "import demo" || goto error
echo Open http://127.0.0.1:8007/swagger/
%PYTHON% manage.py runserver 127.0.0.1:8007
:error
pause
