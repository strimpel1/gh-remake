@echo off
rem Builds the programs of episode 12 (MSVC, 64-bit, no optimisation). Run it from this folder.
rem   target.exe        episode 10's practice target (target.cpp, the same code)
rem   trainer.exe       the trainer you can leave running: Process, read/write templates, Patch, console handler
rem   peek.exe          reads a few bytes of a module (PROCESS_VM_READ only), to check what is really there
rem   trainer_ep10.exe  episode 10's trainer.cpp, unchanged: it restores only on End (the problem this episode fixes)
rem If cl is not on the PATH, open "x64 Native Tools Command Prompt for VS" first.
setlocal
where cl >nul 2>nul || call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /Od /EHsc target.cpp
cl /nologo /Od /EHsc /std:c++17 trainer.cpp
cl /nologo /Od /EHsc peek.cpp
rem trainer_ep10.exe needs episode 10's folder next to this one (the whole repository); without it, it is skipped.
if exist ..\..\ep10-write-it-back\lab\trainer.cpp cl /nologo /Od /EHsc /Fotrainer_ep10.obj /Fetrainer_ep10.exe ..\..\ep10-write-it-back\lab\trainer.cpp
del /q *.obj 2>nul
endlocal
