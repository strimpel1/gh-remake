@echo off
rem Builds the programs of episode 11 (MSVC, 64-bit, no optimisation). Run it from this folder.
rem   build1\findme.exe, build2\findme.exe   episode 8's practice program, before and after its "update"
rem   trainer.exe                            finds the code by its bytes, then patches it (the episode's code)
rem   solutions\scan_all.exe                 practice level 2: the whole process, not only the module
rem In the episode the trainer is built in Visual Studio (Console App, x64 / Debug); this file is for a terminal.
rem If cl is not on the PATH, open "x64 Native Tools Command Prompt for VS" first.
setlocal
where cl >nul 2>nul || call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
if not exist build1 mkdir build1
if not exist build2 mkdir build2
cl /nologo /Od /EHsc /DBUILD=1 /FAc /Fabuild1\findme.cod /Fobuild1\findme.obj /Febuild1\findme.exe findme.cpp
cl /nologo /Od /EHsc /DBUILD=2 /FAc /Fabuild2\findme.cod /Fobuild2\findme.obj /Febuild2\findme.exe findme.cpp
cl /nologo /Od /EHsc /W4 trainer.cpp
if exist solutions\scan_all.cpp cl /nologo /Od /EHsc /W4 /Fosolutions\scan_all.obj /Fesolutions\scan_all.exe solutions\scan_all.cpp
del /q *.obj solutions\*.obj 2>nul
endlocal
