#!/usr/bin/env python3
"""
最终的 gro 文件格式修复脚本
处理所有类型的分子格式：TIP3、SOD、CL等
"""

import sys
import re

def fix_gro_format(input_file, output_file):
    """
    修复 gro 文件的格式问题
    """
    with open(input_file, 'r') as f:
        lines = f.readlines()
    
    # 保留前两行（标题和原子数）
    fixed_lines = lines[:2]
    
    # 处理坐标行
    for i, line in enumerate(lines[2:], start=3):
        if line.strip():  # 跳过空行
            # 检查是否是坐标行（不是盒子信息行）
            if len(line.strip()) > 20 and not line.strip().startswith('30.00000'):
                # 使用更灵活的正则表达式来解析
                # 匹配：可选的空格 + 分子编号(变长) + 分子名(变长) + 原子名(变长) + 原子编号(变长) + 坐标
                pattern = r'\s*(\d+)(\w+)\s+(\w+)(\d+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)'
                match = re.match(pattern, line)
                
                if match:
                    mol_num = match.group(1)
                    mol_name = match.group(2)
                    atom_name = match.group(3)
                    atom_num = match.group(4)
                    x_coord = float(match.group(5))
                    y_coord = float(match.group(6))
                    z_coord = float(match.group(7))
                    
                    # 重新格式化，确保正确的对齐
                    # 分子编号右对齐到5位，分子名左对齐到5位，原子名右对齐到5位，原子编号右对齐到5位
                    fixed_line = f"{mol_num:>5}{mol_name:<5}{atom_name:>5}{atom_num:>5}{x_coord:>8.3f}{y_coord:>8.3f}{z_coord:>8.3f}\n"
                    fixed_lines.append(fixed_line)
                else:
                    # 尝试另一种格式：分子编号(变长) + 分子名(变长) + 原子名(变长) + 原子编号(变长) + 坐标
                    pattern2 = r'(\d+)(\w+)\s+(\w+)(\d+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)'
                    match2 = re.match(pattern2, line)
                    
                    if match2:
                        mol_num = match2.group(1)
                        mol_name = match2.group(2)
                        atom_name = match2.group(3)
                        atom_num = match2.group(4)
                        x_coord = float(match2.group(5))
                        y_coord = float(match2.group(6))
                        z_coord = float(match2.group(7))
                        
                        # 重新格式化
                        fixed_line = f"{mol_num:>5}{mol_name:<5}{atom_name:>5}{atom_num:>5}{x_coord:>8.3f}{y_coord:>8.3f}{z_coord:>8.3f}\n"
                        fixed_lines.append(fixed_line)
                    else:
                        print(f"警告：第{i}行无法解析: {line.strip()}")
                        fixed_lines.append(line)
            else:
                # 保留盒子信息行
                fixed_lines.append(line)
    
    # 写入修复后的文件
    with open(output_file, 'w') as f:
        f.writelines(fixed_lines)
    
    print(f"格式修复完成！输出文件：{output_file}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python fix_gro_format_final.py input.gro output.gro")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    fix_gro_format(input_file, output_file) 