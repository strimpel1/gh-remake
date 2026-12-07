@echo off
rem Builds the practice programs of episode 10 (MSVC, 64-bit, no optimisation): target.exe, trainer.exe, and two
rem mistakes on purpose: trainer_forgot.exe (opens the process without PROCESS_VM_OPERATION) and
rem trainer_noprotect.exe (writes the code without VirtualProtectEx).
rem Run it from this folder. If cl is not on the PATH, open "x64 Native Tools Command Prompt for VS" first.
setlocal
where cl >nul 2>nul || call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /Od /EHsc target.cpp
cl /nologo /Od /EHsc trainer.cpp
cl /nologo /Od /EHsc /DFORGET_VM_OPERATION /Fotrainer_forgot.obj /Fetrainer_forgot.exe trainer.cpp
cl /nologo /Od /EHsc /DNO_PROTECT /Fotrainer_noprotect.obj /Fetrainer_noprotect.exe trainer.cpp
del /q *.obj 2>nul
endlocal
