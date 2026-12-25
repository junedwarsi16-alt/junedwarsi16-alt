@echo off
REM Render Scenes 3-8 in order.
REM   render_all.bat            final quality on the GPU
REM   render_all.bat --preview  quick half-resolution check
REM Edit the next line if Blender is installed somewhere else.
set BLENDER="C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
cd /d "%~dp0"
for %%s in (scene3_smoke_enters scene4_cilia scene5_mucus scene6_alveoli scene7_copd_cancer) do (
  echo === %%s ===
  %BLENDER% -b -P %%s.py -- --render --gpu %*
)
%BLENDER% -b -P scene8_final_warning.py -- --variant healthy --render --gpu %*
%BLENDER% -b -P scene8_final_warning.py -- --variant damaged --render --gpu %*
echo Done. Videos are in the renders folder.
pause
