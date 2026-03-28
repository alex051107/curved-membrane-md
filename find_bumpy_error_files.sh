#!/bin/bash

# 查找BUMPy运行后系统报错产生的文件
# 适用于longleaf集群环境

echo "========================================"
echo "搜索BUMPy运行后的错误文件"
echo "========================================"

# 设置搜索目录（根据需要修改）
SEARCH_DIRS=(
    "$HOME"
    "/work/users/$(whoami)"
    "/pine/scr/$(whoami:0:1)/$(whoami)"
    "."
)

echo "1. 搜索SLURM作业输出文件..."
echo "----------------------------------------"
for dir in "${SEARCH_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo "在 $dir 中搜索..."
        # 查找SLURM输出文件
        find "$dir" -name "slurm-*.out" -mtime -7 2>/dev/null | head -20
        find "$dir" -name "slurm-*.err" -mtime -7 2>/dev/null | head -20
        # 查找包含bumpy的SLURM文件
        find "$dir" -name "*bumpy*.out" -mtime -7 2>/dev/null | head -10
        find "$dir" -name "*bumpy*.err" -mtime -7 2>/dev/null | head -10
    fi
done

echo ""
echo "2. 搜索Python错误和崩溃文件..."
echo "----------------------------------------"
for dir in "${SEARCH_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo "在 $dir 中搜索..."
        # 查找Python崩溃转储文件
        find "$dir" -name "core.*" -mtime -7 2>/dev/null | head -10
        find "$dir" -name "python.core" -mtime -7 2>/dev/null | head -10
        # 查找包含error或exception的日志文件
        find "$dir" -name "*.log" -mtime -7 -exec grep -l -i "error\|exception\|traceback" {} \; 2>/dev/null | head -10
    fi
done

echo ""
echo "3. 搜索BUMPy相关的临时文件和输出..."
echo "----------------------------------------"
for dir in "${SEARCH_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo "在 $dir 中搜索..."
        # 查找BUMPy相关文件
        find "$dir" -name "*bumpy*" -mtime -7 2>/dev/null | head -15
        find "$dir" -name "*BUMPy*" -mtime -7 2>/dev/null | head -15
        # 查找可能的临时文件
        find "$dir" -name "tmp_*" -mtime -7 2>/dev/null | head -10
        find "$dir" -name "*.tmp" -mtime -7 2>/dev/null | head -10
    fi
done

echo ""
echo "4. 搜索最近修改的PDB和相关文件..."
echo "----------------------------------------"
for dir in "${SEARCH_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo "在 $dir 中搜索..."
        # 查找最近的PDB文件
        find "$dir" -name "*.pdb" -mtime -7 2>/dev/null | head -10
        # 查找最近的topology文件
        find "$dir" -name "*.top" -mtime -7 2>/dev/null | head -10
        find "$dir" -name "*.itp" -mtime -7 2>/dev/null | head -10
    fi
done

echo ""
echo "5. 检查系统日志中的相关错误..."
echo "----------------------------------------"
# 检查最近的系统消息（如果有权限）
if command -v journalctl &> /dev/null; then
    echo "检查系统日志..."
    journalctl --user --since "7 days ago" | grep -i -C2 "python\|bumpy\|error" | tail -20 2>/dev/null || echo "无法访问系统日志"
fi

echo ""
echo "6. 搜索包含'killed'或'terminated'的文件..."
echo "----------------------------------------"
for dir in "${SEARCH_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        echo "在 $dir 中搜索..."
        find "$dir" -type f -mtime -7 -exec grep -l -i "killed\|terminated\|segmentation fault\|memory error" {} \; 2>/dev/null | head -10
    fi
done

echo ""
echo "7. 检查磁盘使用情况..."
echo "----------------------------------------"
echo "当前目录磁盘使用："
du -sh . 2>/dev/null || echo "无法获取磁盘使用信息"
echo ""
echo "工作目录磁盘使用："
if [ -d "/work/users/$(whoami)" ]; then
    du -sh "/work/users/$(whoami)" 2>/dev/null || echo "无法访问工作目录"
fi

echo ""
echo "========================================"
echo "搜索完成！"
echo "========================================"
echo "提示："
echo "- 如果找到SLURM输出文件，使用 'cat filename' 查看详细错误"
echo "- 如果找到core文件，可能是程序崩溃产生的"
echo "- 检查最近的.log文件可能包含有用的错误信息"
echo "- 使用 'ls -lt' 按时间排序查看最近的文件"


