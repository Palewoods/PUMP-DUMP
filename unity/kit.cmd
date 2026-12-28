@echo off
rem Makes the materials, kit, pipeline, scene and settings again, without opening the editor. "kit.cmd Player" also builds the game into unity\Build.
set DO=%1
if "%DO%"=="" set DO=Kit
"C:\Program Files\Unity\Hub\Editor\6000.3.13f1\Editor\Unity.exe" -batchmode -quit -projectPath "%~dp0." -executeMethod PumpDump.EditorTools.Build.%DO% -logFile "%~dp0Logs\kit.log"
