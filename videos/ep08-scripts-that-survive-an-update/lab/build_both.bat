@echo off
rem Builds findme.cpp twice (64-bit, no optimisation): build1\findme.exe and build2\findme.exe (the "update").
rem Run it from this folder. If cl is not on the PATH, open "x64 Native Tools Command Prompt for VS" first.
setlocal
where cl >nul 2>nul || call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
if not exist build1 mkdir build1
if not exist build2 mkdir build2
cl /nologo /Od /EHsc /DBUILD=1 /FAc /Fabuild1\findme.cod /Fobuild1\findme.obj /Febuild1\findme.exe findme.cpp
cl /nologo /Od /EHsc /DBUILD=2 /FAc /Fabuild2\findme.cod /Fobuild2\findme.obj /Febuild2\findme.exe findme.cpp
endlocal
