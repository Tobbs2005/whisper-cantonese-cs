#!/usr/bin/env bash
# Run one or more training configs on the Google Cloud L4 VM, then shut the VM down so it stops billing.
#
#   nohup bash scripts/gcp_run.sh configs/R2_medium_full.yaml configs/R2b_medium_lora.yaml > gcp_run.log 2>&1 &
#
# Safe to log out after starting it. Results land in results/<name>/ and runs/<name>/.
# Copy them back with:  gcloud compute scp --recurse whisper-l4:~/whisper-cantonese-cs/results ./  --zone <zone>
set -u
cd "$(dirname "$0")/.."
for cfg in "$@"; do
  echo "=== $(date) starting $cfg"
  python scripts/train.py "$cfg" || echo "!!! $cfg failed (exit $?)"
  # keep only the best checkpoint to save disk
  name=$(python -c "import yaml,sys;print(yaml.safe_load(open('$cfg'))['name'])")
  rm -rf runs/"$name"/checkpoint-*
done
echo "=== $(date) all done, shutting down"
sudo shutdown -h now
