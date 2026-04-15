@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   S7 PLC MCP Server - 安装脚本 (Windows)
echo ========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 Python，请先安装 Python 3.11+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

:: 检查 Python 版本
for /f "tokens=2" %%a in ('python --version 2^>^&1') do set PYVER=%%a
echo [信息] Python 版本: %PYVER%

:: 安装依赖
echo.
echo [信息] 正在安装依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [错误] 依赖安装失败，请检查网络连接
    pause
    exit /b 1
)

:: 验证安装
echo.
echo [信息] 验证安装...
python -c "import snap7; print('  python-snap7 OK')" || goto :err
python -c "from mcp.server import FastMCP; print('  mcp SDK OK')" || goto :err

echo.
echo ========================================
echo   安装完成！
echo ========================================
echo.
echo 下一步: 编辑 mcporter.json 添加 s7-plc 条目
echo 配置模板请见 README.md
echo.
pause
exit /b 0

:err
echo.
echo [错误] 验证失败，请检查安装日志
pause
exit /b 1
