#!/bin/bash
#SBATCH --job-name=production_5ns_gpu
#SBATCH --partition=gpu
#SBATCH --gres=gpu:v100:1          # Request 1 V100 GPU
#SBATCH --nodes=1                  # Use 1 node
#SBATCH --ntasks=1                 # 1 MPI task
#SBATCH --cpus-per-task=8          # 8 CPU cores per task (full CPU utilization)
#SBATCH --mem=32G                  # 32GB RAM (~70% of available memory on GPU node)
#SBATCH --time=04:00:00            # 4 hours (should be enough for 5ns)
#SBATCH --output=production_5ns.%j.out
#SBATCH --error=production_5ns.%j.err
#SBATCH --mail-type=ALL
#SBATCH --mail-user=liualex@unc.edu

# Performance and resource monitoring
echo "=========================================="
echo "GPU Production MD Simulation - 5ns"
echo "Job ID: $SLURM_JOB_ID"
echo "Start time: $(date)"
echo "Node: $SLURM_NODELIST"
echo "=========================================="

# Load GROMACS module
module load gromacs/2025.2

# Check GPU availability
nvidia-smi
echo "GPU check completed"

# Monitor system resources
echo "=== System Resources ==="
free -h
echo "CPU cores: $SLURM_CPUS_PER_TASK"
echo "Memory allocated: ${SLURM_MEM_PER_NODE}MB"

# Set environment variables for optimal performance
export GMX_GPU_DD_COMMS=true
export GMX_GPU_PME_PP_COMMS=true
export GMX_FORCE_UPDATE_DEFAULT_GPU=true
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK

# Prepare input files
echo "=== Preparing simulation ==="
# Generate TPR file with optimized parameters
gmx grompp -f production_5ns_optimized.mdp \
           -c ../npt.gro \
           -t ../npt.cpt \
           -p ../topol.top \
           -n ../index.ndx \
           -o production_5ns.tpr \
           -maxwarn 2

if [ $? -ne 0 ]; then
    echo "Error: grompp failed"
    exit 1
fi

echo "TPR file generated successfully"

# Run MD simulation with full GPU acceleration
echo "=== Starting MD simulation ==="
echo "Using GPU acceleration for all calculations"

# Monitor performance during simulation
(
    sleep 60  # Wait for simulation to start
    while pgrep -f "gmx.*mdrun" > /dev/null; do
        echo "=== Performance Monitor $(date) ==="
        nvidia-smi --query-gpu=utilization.gpu,utilization.memory,memory.used,memory.total --format=csv,noheader,nounits
        free -h | grep "Mem:"
        top -bn1 | grep "Cpu(s)" | awk '{print "CPU Usage: " $2}'
        echo "---"
        sleep 300  # Monitor every 5 minutes
    done
) &

# Run GROMACS with optimal GPU settings
gmx mdrun -deffnm production_5ns \
          -ntmpi 1 \
          -ntomp $SLURM_CPUS_PER_TASK \
          -nb gpu \
          -pme gpu \
          -bonded gpu \
          -update gpu \
          -pin on \
          -pinoffset 0 \
          -pinstride 1 \
          -nstlist 40 \
          -resetstep 100000 \
          -maxh 3.5

# Check if simulation completed successfully
if [ $? -eq 0 ]; then
    echo "=========================================="
    echo "✅ Production simulation completed successfully!"
    echo "End time: $(date)"
    
    # Final performance summary
    echo "=== Final GPU Utilization ==="
    nvidia-smi
    
    echo "=== Generated files ==="
    ls -lh production_5ns.*
    
    # Quick analysis of trajectory
    echo "=== Trajectory info ==="
    gmx check -f production_5ns.xtc
    
else
    echo "❌ Simulation failed with exit code $?"
    echo "Check error file: production_5ns.${SLURM_JOB_ID}.err"
fi

echo "=========================================="


