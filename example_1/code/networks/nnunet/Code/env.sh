# Sourced by every job: builds the environment on the node's local disk from wheels/ (no internet,
# nothing left on /scratch), sets the nnU-Net folders and the guards. Files are private to the owner (umask 077).
umask 077
module load python3/3.12.1
cd /scratch/PROJECT/USER/CyprusNN
: "${PBS_JOBFS:?run this as a PBS job: it needs the local disk of the node}"
python3 -m venv $PBS_JOBFS/venv
source $PBS_JOBFS/venv/bin/activate
pip install --no-index --find-links wheels --no-cache-dir -q torch==2.8.0 torchvision==0.23.0 nnunetv2==2.8.1 SimpleITK \
  || { echo "environment build failed"; exit 1; }
mkdir -p Results; pip freeze > Results/pip_freeze.txt
export nnUNet_raw=/scratch/PROJECT/USER/CyprusNN/work/nnUNet_raw
export nnUNet_preprocessed=/scratch/PROJECT/USER/CyprusNN/work/nnUNet_preprocessed
export nnUNet_results=/scratch/PROJECT/USER/CyprusNN/work/nnUNet_results
export nnUNet_n_proc_DA=10
export TORCHINDUCTOR_CACHE_DIR=$PBS_JOBFS/cache/inductor
export TRITON_CACHE_DIR=$PBS_JOBFS/cache/triton
export TMPDIR=$PBS_JOBFS/tmp; mkdir -p $TMPDIR
export WANDB_MODE=offline
DS=901; CFG=2d; PLANS=nnUNetResEncUNetLPlans; PRE=$nnUNet_preprocessed/Dataset901_CyprusRegions
mkdir -p Results/logs work
# Number of preprocessed cases (76 when preprocessing finished).
n_preprocessed() { ls $PRE/nnUNetPlans_2d/*_seg.b2nd 2>/dev/null | wc -l; }
# Abort unless preprocessing finished and the fixed split is in place (written again if missing; refused if different).
ready_to_train() {
  [ "$(n_preprocessed)" -eq 76 ] || { echo "$(date) preprocessing incomplete ($(n_preprocessed)/76 cases): run gadi_preprocess.sh first"; exit 1; }
  python3 -u Code/prepare_nnunet.py splits --data data --preprocessed $nnUNet_preprocessed || exit 1
}
