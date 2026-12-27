@echo off
rem Runs the edit-mode tests without opening the editor. Results: unity\Logs\tests.xml
"C:\Program Files\Unity\Hub\Editor\6000.3.13f1\Editor\Unity.exe" -batchmode -nographics -projectPath "%~dp0." -runTests -testPlatform EditMode -testResults "%~dp0Logs\tests.xml" -logFile "%~dp0Logs\tests.log"
