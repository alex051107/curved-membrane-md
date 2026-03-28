#!/usr/bin/env python3
"""
精确替换 gro 文件中的分子名，保持严格的格式要求
"""

import sys
import re

def fix_molecule_names(input_file, output_file):
    """
    精确替换分子名，保持 gro 文件格式
    """
    with open(input_file, 'r') as f:
        lines = f.readlines()
    
    # 保留前两行（标题和原子数）
    fixed_lines = lines[:2]
    
    # 处理坐标行
    for line in lines[2:]:
        if line.strip():  # 跳过空行
            # 检查是否是坐标行（不是盒子信息行）
            if len(line.strip()) > 20 and not line.strip().startswith('30.00000'):
                # 使用更灵活的正则表达式匹配 gro 格式
                # 格式：可选的空格 + 分子编号 + 分子名(5位) + 原子名(5位) + 原子编号 + 坐标
                pattern = r'(\s*\d+)(\w{5})(\w{5})(\d+)(\s+[-.\d]+)(\s+[-.\d]+)(\s+[-.\d]+)'
                match = re.match(pattern, line)
                
                if match:
                    mol_num_part = match.group(1)  # 包括前导空格
                    mol_name = match.group(2)
                    atom_name = match.group(3)
                    atom_num = match.group(4)
                    x_coord = match.group(5)
                    y_coord = match.group(6)
                    z_coord = match.group(7)
                    
                    # 替换分子名
                    if mol_name.strip() == 'PLPI':
                        mol_name = 'PLPI25'
                    
                    # 重新构建行，保持原始格式
                    new_line = f"{mol_num_part}{mol_name}{atom_name}{atom_num}{x_coord}{y_coord}{z_coord}\n"
                    fixed_lines.append(new_line)
                else:
                    # 如果正则表达式不匹配，保持原行不变
                    fixed_lines.append(line)
            else:
                fixed_lines.append(line)
        else:
            fixed_lines.append(line)
    
    # 写入输出文件
    with open(output_file, 'w') as f:
        f.writelines(fixed_lines)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python3 fix_molecule_names_v3.py input.gro output.gro")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    
    fix_molecule_names(input_file, output_file)
    print(f"已成功处理文件: {input_file} -> {output_file}") 