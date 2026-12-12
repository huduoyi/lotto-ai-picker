@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo 正在从官方接口更新开奖数据...
python update_data.py
pause
