@echo off
setlocal
cd /d "%~dp0.."
for /f "tokens=*" %%i in ('"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath') do set "VS=%%i"
call "%VS%\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1
if not exist Saved\Review mkdir Saved\Review
cl /nologo /std:c++20 /EHsc /W4 /O2 Tests\Service.cpp /FoSaved\Service.obj /FeSaved\Service.exe && Saved\Service.exe
