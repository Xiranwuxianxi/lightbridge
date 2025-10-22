@echo off
:: 资料共享盒启动脚本

echo.
echo ?? 正在启动「资料共享盒」...
echo.

:: 检查是否在项目目录下
if not exist "venv\Scripts\activate.bat" (
    echo ? 错误：未找到虚拟环境 venv！
    echo 请确保 venv 文件夹和 start.bat 在同一目录。
    echo.
    pause
    exit /b 1
)

:: 激活虚拟环境
call venv\Scripts\activate.bat

:: 安装项目依赖（仅首次运行时需要手动取消注释）
REM pip install -r requirements.txt

:: 检查 Python 是否可用
where python >nul 2>&1
if errorlevel 1 (
    echo ? 错误：Python 未安装或未在 PATH 中
    pause
    exit /b 1
)

:: 运行主程序
echo ? 已激活虚拟环境，正在启动服务...
echo.
python app.py

:: 如果窗口关闭前提示一下
echo.
echo ?? 服务已停止。
pause
