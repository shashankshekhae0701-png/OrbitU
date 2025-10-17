@echo off
setlocal

REM === Set your JavaFX SDK path here ===
set PATH_TO_FX=C:\javafx-sdk-22\lib

echo Compiling OrbitU Java files...
javac --module-path "%PATH_TO_FX%" --add-modules javafx.controls OrbitUGUI.java MathModule.java

if errorlevel 1 (
    echo Compilation failed!
    pause
    exit /b
)

echo Starting OrbitU GUI...
java --module-path "%PATH_TO_FX%" --add-modules javafx.controls OrbitUGUI

pause
