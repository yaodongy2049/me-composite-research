@echo off
REM 磁电复合材料传感器论文预警系统 - Windows批处理脚本
REM 
REM 使用说明：
REM 1. 将此文件和 me_sensor_paper_alert.py 放在同一目录
REM 2. 双击运行此批处理文件
REM 3. 或在Windows任务计划程序中配置定时运行
REM

echo ========================================
echo 磁电复合材料传感器论文预警系统
echo ========================================
echo.

REM 切换到脚本所在目录
cd /d %~dp0

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误：未找到Python，请先安装Python 3.6或更高版本
    echo 下载地址：https://www.python.org/downloads/
    pause
    exit /b 1
)

echo 正在运行论文预警系统...
echo.

REM 运行Python脚本（检索过去7天的论文）
python me_sensor_paper_alert.py --days 7

REM 检查是否成功
if errorlevel 1 (
    echo.
    echo 运行出错，请检查错误信息
) else (
    echo.
    echo 运行完成！报告已生成在当前目录
)

echo.
pause
