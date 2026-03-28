#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
分析BUMPy运行后的错误文件
适用于longleaf集群环境
"""

import os
import glob
import re
from datetime import datetime, timedelta
import subprocess

def find_recent_files(pattern, days=7):
    """查找最近几天的文件"""
    files = []
    try:
        # 使用find命令查找最近的文件
        cmd = f"find . -name '{pattern}' -mtime -{days} 2>/dev/null"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        files = result.stdout.strip().split('\n') if result.stdout.strip() else []
    except Exception as e:
        print(f"搜索文件时出错: {e}")
    return [f for f in files if f]

def analyze_slurm_file(filepath):
    """分析SLURM输出文件"""
    print(f"\n分析文件: {filepath}")
    print("-" * 50)
    
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        # 查找常见错误模式
        error_patterns = [
            (r'(?i)error.*', "错误信息"),
            (r'(?i)exception.*', "异常信息"),
            (r'(?i)traceback.*', "Python回溯"),
            (r'(?i)killed.*', "进程被杀死"),
            (r'(?i)segmentation fault.*', "段错误"),
            (r'(?i)memory.*error.*', "内存错误"),
            (r'(?i)out of memory.*', "内存不足"),
            (r'(?i)timeout.*', "超时"),
            (r'(?i)permission denied.*', "权限错误"),
            (r'(?i)no such file.*', "文件不存在"),
        ]
        
        found_errors = []
        for pattern, description in error_patterns:
            matches = re.findall(pattern, content, re.MULTILINE)
            if matches:
                found_errors.append((description, matches[:3]))  # 只显示前3个匹配
        
        if found_errors:
            print("发现的错误:")
            for desc, matches in found_errors:
                print(f"  {desc}:")
                for match in matches:
                    print(f"    {match.strip()}")
        else:
            print("未发现明显错误模式")
            
        # 显示文件的最后几行
        lines = content.split('\n')
        if len(lines) > 10:
            print(f"\n文件最后10行:")
            for line in lines[-10:]:
                if line.strip():
                    print(f"  {line}")
                    
    except Exception as e:
        print(f"读取文件时出错: {e}")

def check_disk_space():
    """检查磁盘空间"""
    print("\n磁盘空间检查:")
    print("-" * 50)
    
    try:
        # 检查当前目录
        result = subprocess.run("df -h .", shell=True, capture_output=True, text=True)
        print("当前目录磁盘使用:")
        print(result.stdout)
        
        # 检查工作目录
        work_dir = f"/work/users/{os.getenv('USER', 'unknown')}"
        if os.path.exists(work_dir):
            result = subprocess.run(f"df -h {work_dir}", shell=True, capture_output=True, text=True)
            print("工作目录磁盘使用:")
            print(result.stdout)
            
    except Exception as e:
        print(f"检查磁盘空间时出错: {e}")

def main():
    print("======================================")
    print("BUMPy错误文件分析工具")
    print("======================================")
    
    # 1. 查找SLURM输出文件
    print("\n1. 搜索SLURM输出文件...")
    slurm_patterns = ['slurm-*.out', 'slurm-*.err', '*bumpy*.out', '*bumpy*.err']
    
    slurm_files = []
    for pattern in slurm_patterns:
        files = find_recent_files(pattern, 7)
        slurm_files.extend(files)
    
    if slurm_files:
        print(f"找到 {len(slurm_files)} 个SLURM相关文件:")
        for f in slurm_files:
            print(f"  {f}")
            
        # 分析最新的几个文件
        slurm_files.sort(key=lambda x: os.path.getmtime(x) if os.path.exists(x) else 0, reverse=True)
        for f in slurm_files[:3]:  # 只分析最新的3个文件
            if os.path.exists(f):
                analyze_slurm_file(f)
    else:
        print("未找到SLURM输出文件")
    
    # 2. 查找Python相关错误文件
    print("\n\n2. 搜索Python错误文件...")
    python_patterns = ['*.log', 'core.*', 'python.core']
    
    python_files = []
    for pattern in python_patterns:
        files = find_recent_files(pattern, 7)
        python_files.extend(files)
    
    if python_files:
        print(f"找到 {len(python_files)} 个Python相关文件:")
        for f in python_files:
            print(f"  {f}")
    else:
        print("未找到Python错误文件")
    
    # 3. 查找BUMPy相关文件
    print("\n\n3. 搜索BUMPy相关文件...")
    bumpy_patterns = ['*bumpy*', '*BUMPy*']
    
    bumpy_files = []
    for pattern in bumpy_patterns:
        files = find_recent_files(pattern, 7)
        bumpy_files.extend(files)
    
    if bumpy_files:
        print(f"找到 {len(bumpy_files)} 个BUMPy相关文件:")
        for f in bumpy_files:
            try:
                stat = os.stat(f)
                size = stat.st_size
                mtime = datetime.fromtimestamp(stat.st_mtime)
                print(f"  {f} (大小: {size} bytes, 修改时间: {mtime})")
            except:
                print(f"  {f}")
    else:
        print("未找到BUMPy相关文件")
    
    # 4. 检查磁盘空间
    check_disk_space()
    
    # 5. 提供建议
    print("\n\n建议的下一步操作:")
    print("-" * 50)
    print("1. 检查最新的SLURM输出文件中的错误信息")
    print("2. 如果发现内存错误，考虑减少并行度或增加内存请求")
    print("3. 如果发现磁盘空间不足，清理临时文件或使用更大的存储")
    print("4. 如果发现权限错误，检查文件和目录权限")
    print("5. 重新提交作业前，确保修复了发现的问题")
    
    print("\n有用的命令:")
    print("- 查看SLURM作业状态: squeue -u $USER")
    print("- 查看作业历史: sacct -u $USER --starttime=2024-01-01")
    print("- 查看节点状态: sinfo")
    print("- 清理临时文件: find . -name '*.tmp' -delete")

if __name__ == "__main__":
    main()


