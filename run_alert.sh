#!/bin/bash
# 磁电复合材料传感器论文预警系统 - Linux/macOS Shell脚本
#
# 使用说明：
# 1. 赋予执行权限：chmod +x run_alert.sh
# 2. 运行脚本：./run_alert.sh
# 3. 或在crontab中配置定时运行：
#    crontab -e
#    添加：0 9 * * 1 /path/to/run_alert.sh
#

echo "========================================"
echo "磁电复合材料传感器论文预警系统"
echo "========================================"
echo ""

# 切换到脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误：未找到Python3，请先安装Python 3.6或更高版本"
    exit 1
fi

echo "正在运行论文预警系统..."
echo ""

# 运行Python脚本（检索过去7天的论文）
python3 me_sensor_paper_alert.py --days 7

# 检查是否成功
if [ $? -eq 0 ]; then
    echo ""
    echo "运行完成！报告已生成在当前目录"
    
    # 可选：打开HTML报告（macOS）
    # latest_html=$(ls -t paper_alert_*.html | head -1)
    # if [ -n "$latest_html" ]; then
    #     open "$latest_html"
    # fi
else
    echo ""
    echo "运行出错，请检查错误信息"
    exit 1
fi
