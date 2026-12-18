robocopy %~dp0 \\KleinNAS\HAB\dev2 /E /XF *.pyc /XD __pycache__ /XD .git /XD .vs /LOG:%~dp0..\log\HeatControl_release.log
robocopy %~dp0..\TimeRules \\KleinNAS\HAB\dev2\TimeRules /E /XF *.pyc /XD __pycache__ /XD .git /LOG:%~dp0..\log\TimeRules_release.log
