@echo off
rem Builds the practice programs of episode 9 (MSVC, 64-bit, no optimisation): target.exe, reader.exe,
rem reader_mistake.exe (the same reader with the 8-byte pointer mistake, on purpose) and modules.exe.
rem Run it from this folder. If cl is not on the PATH, open "x64 Native Tools Command Prompt for VS" first.
setlocal
where cl >nul 2>nul || call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /Od /EHsc target.cpp
cl /nologo /Od /EHsc reader.cpp
cl /nologo /Od /EHsc modules.cpp
cl /nologo /Od /EHsc /DMISTAKE /Foreader_mistake.obj /Fereader_mistake.exe reader.cpp
del /q *.obj 2>nul
endlocal
