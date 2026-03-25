@echo off
chcp 65001 >nul
echo ================================
echo 智能模拟键入助手 - 环境设置
echo ================================
echo.

echo [1/3] 检查 Python 安装...
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python，请先安装 Python 3.6+
    pause
    exit /b 1
)
echo [成功] Python 已安装

echo.
echo [2/3] 升级 pip...
python -m pip install --upgrade pip

echo.
echo [3/3] 安装依赖...
pip install -r requirements.txt

echo.
echo ================================
echo 环境设置完成！
echo 运行程序：python main.py
echo ================================
pause
