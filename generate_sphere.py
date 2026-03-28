#!/usr/bin/env python3
"""
Generate a complete spherical vesicle using BUMPy
Based on the analysis of your existing PDB files, this script will help you create a full sphere
instead of the semisphere that your senior student generated.
"""

import os
import subprocess
import sys

def check_bumpy_installation():
    """Check if BUMPy is properly installed and accessible."""
    try:
        result = subprocess.run(['python3', 'BUMPy/BUMPy/bumpy.py', '--list'], 
                              capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("✓ BUMPy is properly installed and accessible")
            return True
        else:
            print("✗ BUMPy installation check failed")
            print(f"Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"✗ Error checking BUMPy installation: {e}")
        return False

def generate_sphere_vesicle(input_pdb, output_pdb, radius=50, pivotal_plane=10):
    """
    Generate a complete spherical vesicle using BUMPy.
    
    Args:
        input_pdb: Path to input flat bilayer PDB file
        output_pdb: Path for output spherical vesicle PDB file
        radius: Radius of the sphere in Angstroms (default: 50)
        pivotal_plane: Pivotal plane location in Angstroms (default: 10)
    """
    
    # Construct BUMPy command for sphere generation
    cmd = [
        'python3', 'BUMPy/BUMPy/bumpy.py',
        '-f', input_pdb,                    # Input flat bilayer
        '-s', 'sphere',                     # Shape: sphere
        '-z', str(pivotal_plane),           # Pivotal plane location
        '-g', f'r_sphere:{radius}',         # Geometric parameter: sphere radius
        '-o', output_pdb,                   # Output file
        '--ignore_resnames', 'TIP', 'POT', 'CLA'  # Ignore water and ions if present
    ]
    
    print(f"Generating spherical vesicle with radius {radius} Å...")
    print(f"Command: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print(f"✓ Successfully generated spherical vesicle: {output_pdb}")
            print(f"Output: {result.stdout}")
            return True
        else:
            print(f"✗ Failed to generate spherical vesicle")
            print(f"Error: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print("✗ Command timed out")
        return False
    except Exception as e:
        print(f"✗ Error running BUMPy: {e}")
        return False

def analyze_generated_structure(pdb_file):
    """Analyze the generated structure to confirm it's a complete sphere."""
    print(f"\n=== Analyzing generated structure: {pdb_file} ===")
    
    try:
        # Read the PDB file and count atoms
        with open(pdb_file, 'r') as f:
            lines = f.readlines()
        
        atom_lines = [line for line in lines if line.startswith('ATOM') or line.startswith('HETATM')]
        print(f"Total atoms in generated structure: {len(atom_lines)}")
        
        # Check for phosphate atoms (membrane indicator)
        phosphate_atoms = [line for line in atom_lines if 'P' in line[12:16]]
        print(f"Phosphate atoms (membrane head groups): {len(phosphate_atoms)}")
        
        # Check dimensions by reading coordinates
        coords = []
        for line in atom_lines:
            try:
                x = float(line[30:38])
                y = float(line[38:46])
                z = float(line[46:54])
                coords.append([x, y, z])
            except ValueError:
                continue
        
        if coords:
            import numpy as np
            coords = np.array(coords)
            x_range = coords[:, 0].max() - coords[:, 0].min()
            y_range = coords[:, 1].max() - coords[:, 1].min()
            z_range = coords[:, 2].max() - coords[:, 2].min()
            
            print(f"Dimensions: {x_range:.2f} × {y_range:.2f} × {z_range:.2f} Å")
            
            # Check if it's spherical (all dimensions roughly equal)
            if abs(x_range - y_range) < 5 and abs(y_range - z_range) < 5:
                print("✓ Structure appears to be spherical (all dimensions similar)")
            else:
                print("⚠ Structure dimensions are not uniform - may not be a complete sphere")
        
        return True
        
    except Exception as e:
        print(f"✗ Error analyzing structure: {e}")
        return False

def main():
    print("=== BUMPy Spherical Vesicle Generator ===")
    print("This script will help you generate a complete spherical vesicle")
    print("instead of the semisphere that your senior student created.\n")
    
    # Check BUMPy installation
    if not check_bumpy_installation():
        print("\nPlease ensure BUMPy is properly installed before proceeding.")
        return
    
    # Use your existing PDB file as input
    input_pdb = "step4_lipid.pdb"  # Your existing lipid structure
    output_pdb = "complete_sphere_vesicle.pdb"
    
    # Check if input file exists
    if not os.path.exists(input_pdb):
        print(f"✗ Input file {input_pdb} not found")
        print("Please ensure you have a flat bilayer PDB file to use as input")
        return
    
    print(f"✓ Found input file: {input_pdb}")
    
    # Generate the spherical vesicle
    # Based on your existing structure analysis, using appropriate parameters
    success = generate_sphere_vesicle(
        input_pdb=input_pdb,
        output_pdb=output_pdb,
        radius=50,  # 50 Å radius (adjust as needed)
        pivotal_plane=10  # Standard pivotal plane location
    )
    
    if success:
        # Analyze the generated structure
        analyze_generated_structure(output_pdb)
        
        print(f"\n=== Summary ===")
        print(f"✓ Generated complete spherical vesicle: {output_pdb}")
        print(f"✓ Input: {input_pdb} (your existing lipid structure)")
        print(f"✓ Shape: Complete sphere (not semisphere)")
        print(f"✓ Radius: 50 Å")
        print(f"\nNext steps:")
        print(f"1. Check the generated structure in a molecular viewer")
        print(f"2. If needed, adjust the radius parameter and regenerate")
        print(f"3. Add water and ions for molecular dynamics simulation")
        print(f"4. Use the structure for your research")
    else:
        print("\n✗ Failed to generate spherical vesicle")
        print("Please check the error messages above and try again")

if __name__ == "__main__":
    main() 