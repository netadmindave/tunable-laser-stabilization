@echo off
rem Removes files Laser Lock no longer uses (safe to run more than once).
cd /d "%~dp0laserlock\addons\laser_lock"
for %%F in (rigol_window.py rigol_tabs.py freqmon.py aux_settle.py) do if exist "%%F" (del "%%F" & echo removed %%F)
echo Done.
pause
