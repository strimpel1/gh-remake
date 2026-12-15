@echo off
rem Builds the practice programs of episode 10 with MSVC, 64-bit, no optimisation: target.exe and trainer.exe.
rem Run it from this folder. If cl is not on the PATH, it opens the x64 build tools of Visual Studio 2026 first.
rem (In Visual Studio: a Console App, x64, Debug, with trainer.cpp as its only .cpp file; see the video.)
setlocal
where cl >nul 2>nul || call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /Od /EHsc target.cpp
cl /nologo /Od /EHsc trainer.cpp
del /q *.obj 2>nul
endlocal
