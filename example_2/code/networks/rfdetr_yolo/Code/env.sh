# Sourced by every job: builds the environment on the node's local disk from wheels/ (no internet on compute nodes,
# nothing installed on /scratch), and keeps every library offline. Files are private to the owner (umask 077).
umask 077
module load python3/3.12.1
cd /scratch/PROJECT/USER/MinesNN || exit 1
: "${PBS_JOBFS:?run this as a PBS job: it needs the local disk of the node}"
python3 -m venv $PBS_JOBFS/venv
source $PBS_JOBFS/venv/bin/activate
pip install --no-index --find-links wheels --no-cache-dir -q -r requirements_gadi.txt || { echo "environment build failed"; exit 1; }
mkdir -p Results/logs work; pip freeze > Results/pip_freeze.txt
export MINES_NN_ROOT=/scratch/PROJECT/USER/MinesNN
export RF_HOME=$MINES_NN_ROOT/weights/rf          # rf-detr-medium.pth is read from here (no download)
export YOLO_OFFLINE=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 WANDB_MODE=offline
export YOLO_CONFIG_DIR=$PBS_JOBFS/yolo_cfg MPLCONFIGDIR=$PBS_JOBFS/mpl TMPDIR=$PBS_JOBFS/tmp
# every cache on the node's local disk, never in the home directory (small quota): RF-DETR compiles with torch.compile,
# and its matcher runs a Triton kernel: their caches default to ~/.triton and ~/.cache/torch
export TRITON_CACHE_DIR=$PBS_JOBFS/triton TORCHINDUCTOR_CACHE_DIR=$PBS_JOBFS/inductor XDG_CACHE_HOME=$PBS_JOBFS/cache
export XDG_CONFIG_HOME=$PBS_JOBFS/config HF_HOME=$PBS_JOBFS/hf TORCH_HOME=$PBS_JOBFS/torch
export TRITON_HOME=$PBS_JOBFS/triton_home PYTORCH_KERNEL_CACHE_PATH=$PBS_JOBFS/torch_kernels
mkdir -p $YOLO_CONFIG_DIR $MPLCONFIGDIR $TMPDIR $TRITON_CACHE_DIR $TORCHINDUCTOR_CACHE_DIR $XDG_CACHE_HOME $XDG_CONFIG_HOME $HF_HOME $TORCH_HOME $TRITON_HOME $PYTORCH_KERNEL_CACHE_PATH
