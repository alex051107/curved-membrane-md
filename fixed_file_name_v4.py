#修正 BUMPy 输出文件的命名错误，并整合拓扑信息 - V4版本
import MDAnalysis as mda
import sys

# --- 配置文件 ---
# BUMPy的输出文件 (这些是输入)
input_pdb = 'sphere_membrane_v4.pdb' 
input_top = 'topol_bumpy_v4.top'

# 修复后的文件 (这些是输出)
output_pdb = 'vesicle_final_fixed_v4.pdb'
output_top = 'topol_final_v4.top'

# 原始的CHARMM-GUI拓扑文件 (用于复制模板)
original_charmmgui_top = '../charmm-gui-5640715008 3/gromacs/topol.top'

# --- 1. 修复 PDB 文件中的残基名称 ---
print(f"正在加载 PDB 文件: {input_pdb}...")
try:
    universe = mda.Universe(input_pdb)
    plpi_residues = universe.select_atoms("resname PLPI")
    if len(plpi_residues.residues) > 0:
        print("找到 'PLPI' 残基，正在重命名为 'PLPI24'...")
        for residue in plpi_residues.residues:
            residue.resname = "PLPI24"
        universe.atoms.write(output_pdb)
        print(f"成功修复并保存到: {output_pdb}")
    else:
        print("警告: 在 PDB 文件中未找到 'PLPI' 残基。")
        universe.atoms.write(output_pdb) # 即使没找到也复制一份

except Exception as e:
    print(f"错误: 处理 PDB 文件失败。 {e}")
    sys.exit(1)

# --- 2. 创建一个完整的、修复后的 TOP 文件 ---
print(f"\n正在创建最终的拓扑文件: {output_top}...")
try:
    # 读取原始CHARMM-GUI的topol.top作为模板，保留所有#include和力场设置
    with open(original_charmmgui_top, 'r') as f_in:
        template_lines = f_in.readlines()

    # 读取BUMPy生成的不完整topol.top，只为了获取[ molecules ]部分
    with open(input_top, 'r') as f_in:
        bumpy_lines = f_in.readlines()

    # 找到BUMPy的分子列表
    molecules_section_bumpy = []
    in_section = False
    for line in bumpy_lines:
        if '[ molecules ]' in line:
            in_section = True
        elif in_section and (line.strip() == "" or line.startswith('[')):
            in_section = False
        if in_section:
            molecules_section_bumpy.append(line)

    # 修复分子列表中的命名
    fixed_molecules_section = [line.replace('PLPI', 'PLPI24') for line in molecules_section_bumpy]

    # 找到模板中[ molecules ]的位置并替换它
    final_top_lines = []
    in_molecules_section = False
    for line in template_lines:
        if '[ molecules ]' in line:
            in_molecules_section = True
            final_top_lines.extend(fixed_molecules_section)
            continue  # 跳过原始的[ molecules ]行
        elif in_molecules_section and (line.strip() == "" or line.startswith('[')):
            in_molecules_section = False
            final_top_lines.append(line)  # 添加这个边界行
        
        # 只有在不在molecules section中才添加原始行
        if not in_molecules_section:
            final_top_lines.append(line)
    
    # 如果molecules section之后还有内容，确保添加
    if in_molecules_section:
        # 找到molecules section的结束位置
        for i, line in enumerate(template_lines):
            if '[ molecules ]' in line:
                # 从molecules section之后开始添加
                for j in range(i+1, len(template_lines)):
                    if template_lines[j].strip() == "" or template_lines[j].startswith('['):
                        final_top_lines.append(template_lines[j])
                        break
                    final_top_lines.append(template_lines[j])
                break

    # 写入最终的、完整的、修复后的topol.top文件
    with open(output_top, 'w') as f_out:
        f_out.writelines(final_top_lines)
    print(f"成功创建最终拓扑文件: {output_top}")

except Exception as e:
    print(f"错误: 创建 TOP 文件失败。 {e}")
    sys.exit(1)

print("\n清单完成！所有文件已准备就绪。")
print(f"输出文件:")
print(f"  - PDB文件: {output_pdb}")
print(f"  - 拓扑文件: {output_top}")
print(f"  - 原始BUMPy文件: {input_pdb}, {input_top}")
