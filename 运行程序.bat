@echo off
chcp 65001 >nul
echo ================================
echo 智能模拟键入助手
echo ================================
echo.
echo 正在启动程序（窗口将自动隐藏）...
echo.
echo 如果程序未启动，请双击"运行程序.vbs"文件
echo.
wscript.exe //B 运行程序.vbs
if errorlevel 1 (
    echo.
    echo [错误] 程序运行失败
    echo 请确认已安装依赖：pip install -r requirements.txt
    pause
)
