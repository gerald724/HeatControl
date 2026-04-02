cd %~dp0
call venv\Scripts\activate
set PYTHONPATH=%CD%\util;%PYTHONPATH%
code .