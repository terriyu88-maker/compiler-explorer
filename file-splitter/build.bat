@echo off
chcp 65001 >nul
echo ========================================
echo      文件分割工具 - 编译脚本
echo ========================================
echo.

REM 检查 MinGW 是否安装
where g++ >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未找到 g++ 编译器
    echo.
    echo 请安装 MinGW:
    echo 1. 下载：https://www.mingw-w64.org/
    echo 2. 或使用 MSYS2: https://www.msys2.org/
    echo 3. 或将 MinGW\bin 添加到 PATH 环境变量
    echo.
    pause
    exit /b 1
)

echo [信息] 检测到 g++ 编译器
g++ --version | findstr "g++"
echo.

REM 创建构建目录
if not exist build mkdir build

echo [编译] 正在编译 split_file.exe...
echo.

REM 编译命令
g++ -std=c++11 -O2 -static-libgcc -static-libstdc++ ^
    -o build/split_file.exe ^
    src/main.cpp

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo      编译成功！
    echo ========================================
    echo.
    echo 可执行文件：build\split_file.exe
    echo.
    echo 使用方法:
    echo   build\split_file.exe input.txt 10 20 output.txt
    echo.
    echo 测试运行:
    call build\split_file.exe --version
    echo.
) else (
    echo.
    echo ========================================
    echo      编译失败！
    echo ========================================
    echo.
)

pause
