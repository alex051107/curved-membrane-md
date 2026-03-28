#!/usr/bin/env python3
"""
使用BUMPy将CHARMM-GUI生成的平面膜转换为球形膜
输入：step5_input.pdb (平面膜)
输出：sphere_membrane.pdb 和 sphere_membrane.gro (球形膜)
"""

import sys
import os
sys.path.append('BUMPy')
from BUMPy.bumpy import Molecules, shapes
import numpy as np

def main():
    # 输入文件路径
    input_pdb = "new complete sphere membrane/charmm-gui-5207625826/gromacs/step5_input.pdb"
    
    # 检查输入文件是否存在
    if not os.path.exists(input_pdb):
        print(f"错误：找不到输入文件 {input_pdb}")
        sys.exit(1)
    
    print(f"正在读取平面膜文件: {input_pdb}")
    
    # 读取平面膜结构
    try:
        membrane = Molecules(infile=input_pdb)
        print(f"成功读取膜结构，包含 {len(membrane.coords)} 个原子")
    except Exception as e:
        print(f"读取文件时出错: {e}")
        sys.exit(1)
    
    # 生成球形膜
    print("正在生成球形膜...")
    try:
        # 使用BUMPy生成球形膜，半径设为50埃
        # zo参数是[上叶片偏移, 下叶片偏移]，这里设为[0, 0]表示无偏移
        sphere_membrane = shapes.sphere.gen_shape(membrane, zo=[0, 0], r_sphere=50.0)
        print("球形膜生成成功！")
    except Exception as e:
        print(f"生成球形膜时出错: {e}")
        sys.exit(1)
    
    # 保存为PDB文件
    output_pdb = "sphere_membrane.pdb"
    try:
        sphere_membrane.write_coordinates(output_pdb, position='sphere')
        print(f"球形膜已保存为: {output_pdb}")
    except Exception as e:
        print(f"保存PDB文件时出错: {e}")
        sys.exit(1)
    
    # 保存为GRO文件
    output_gro = "sphere_membrane.gro"
    try:
        sphere_membrane.write_coordinates(output_gro, position='sphere')
        print(f"球形膜已保存为: {output_gro}")
    except Exception as e:
        print(f"保存GRO文件时出错: {e}")
        sys.exit(1)
    
    print("球形膜生成完成！")
    print(f"输出文件:")
    print(f"  - {output_pdb}")
    print(f"  - {output_gro}")

if __name__ == "__main__":
    main() 