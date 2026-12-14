@echo off
rem Builds the practice programs of episode 9 (MSVC, 64-bit, Debug-like: no optimisation), the same files that were
rem typed in Visual Studio in the episode: target.exe, reader_target.exe (the reader as it was for Target),
rem reader.exe (the reader for AssaultCube, after the fix), modules.exe and solutions\fullpath.exe.
rem Run it from this folder. If cl is not on the PATH, open "x64 Native Tools Command Prompt for VS" first.
setlocal
where cl >nul 2>nul || call "C:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
cl /nologo /Od /EHsc /DUNICODE /D_UNICODE target.cpp
cl /nologo /Od /EHsc /DUNICODE /D_UNICODE reader_target.cpp
cl /nologo /Od /EHsc /DUNICODE /D_UNICODE reader.cpp
cl /nologo /Od /EHsc modules.cpp
cl /nologo /Od /EHsc /DUNICODE /D_UNICODE /Fosolutions\fullpath.obj /Fesolutions\fullpath.exe solutions\fullpath.cpp
del /q *.obj solutions\*.obj 2>nul
endlocal
