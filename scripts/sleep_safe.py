"""Stop training right after the next checkpoint is saved, then (optionally) shut the PC down.

    python scripts/sleep_safe.py              # wait for next checkpoint, stop training, shut down in 60 s
    python scripts/sleep_safe.py --no-shutdown
    python scripts/sleep_safe.py --check      # just print status and the next save point, change nothing

Checkpoints are only written at the end of each epoch, so switching the PC off mid-epoch loses up to one
epoch of work. Restart later with run_training.bat: it skips finished runs and resumes from the checkpoint.
"""
import argparse
import json
import math
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG = ROOT / "logs" / "replication.log"
NEEDED = ("trainer_state.json", "optimizer.pt", "scheduler.pt")


def complete_checkpoints():
    return {str(p) for p in ROOT.glob("runs/*/checkpoint-*") if all((p / f).exists() for f in NEEDED)}


def finished_results():
    return {str(p) for p in ROOT.glob("results/*/metrics.json")}


def ps(command):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", command], capture_output=True, text=True)
    return r.stdout.strip()


def training_pids():
    """(queue cmd.exe pids, train.py python pids)"""
    out = ps("Get-CimInstance Win32_Process | ForEach-Object { \"$($_.ProcessId)`t$($_.Name)`t$($_.CommandLine)\" }")
    queue, train = [], []
    for line in out.splitlines():
        parts = line.split("\t", 2)
        if len(parts) < 3:
            continue
        pid, name, cmd = parts
        if name.lower() == "cmd.exe" and re.search(r"run_training|run_replication", cmd, re.I):
            queue.append(pid)
        elif name.lower() == "python.exe" and "train.py" in cmd:
            train.append(pid)
    return queue, train


def status():
    """Current run, step, total steps, seconds per step, and the step of the next checkpoint."""
    tail = LOG.read_bytes()[-20000:].decode("utf-8", "replace")
    runs = re.findall(r"\[6/7\] (\S+?):", tail) or re.findall(r"\[6/7\] (\S+?):", LOG.read_text("utf-8", "replace"))
    run = runs[-1] if runs else None
    prog = re.findall(r"(\d+)/(\d+) \[[^\]]*?,\s*([\d.]+)s/it\]", tail)
    if not run or not prog:
        return run, None
    step, total, spi = int(prog[-1][0]), int(prog[-1][1]), float(prog[-1][2])
    epochs = 5
    cfg = ROOT / "runs" / run / "config.json"
    if cfg.exists():
        epochs = json.loads(cfg.read_text()).get("epochs", 5)
    per_epoch = total // epochs
    nxt = min(total, (step // per_epoch + 1) * per_epoch)
    return run, (step, total, spi, nxt)


def describe():
    run, s = status()
    if not s:
        print(f"current run: {run or 'unknown'} (no progress line yet)")
        return
    step, total, spi, nxt = s
    mins = (nxt - step) * spi / 60
    print(f"current run: {run}, step {step}/{total} at {spi:.2f} s/step")
    print(f"next checkpoint at step {nxt}: about {mins:.0f} min of training, plus the dev evaluation (about 5-10 min)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-shutdown", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    queue, train = training_pids()
    print(f"training queue running: {'yes' if queue or train else 'no'}")
    describe()
    if args.check:
        return

    if queue or train:
        ck0, res0 = complete_checkpoints(), finished_results()
        print("waiting for the next checkpoint to finish saving ... (close this window to cancel)")
        while True:
            time.sleep(15)
            new_ck = complete_checkpoints() - ck0
            new_res = finished_results() - res0
            _, train = training_pids()
            if new_ck:
                print(f"saved: {sorted(new_ck)[-1]}")
                time.sleep(30)  # let the Trainer delete the oldest checkpoint and log
                break
            if new_res:
                print(f"run finished: {sorted(new_res)[-1]}")
                time.sleep(45)  # let the batch script commit the results
                break
            if not train and not training_pids()[0]:
                print("training stopped on its own")
                break
        queue, train = training_pids()
        for pid in queue + train:
            subprocess.run(["taskkill", "/PID", pid, "/T", "/F"], capture_output=True)
        print("training stopped. Restart later by double-clicking run_training.bat: it resumes from the checkpoint.")
        for _ in range(10):  # the killed process can hold the log open for a few seconds
            try:
                with LOG.open("a", encoding="utf-8") as f:
                    f.write(f"=== stopped by sleep_safe {time.strftime('%Y-%m-%d %H:%M')}\n")
                break
            except PermissionError:
                time.sleep(2)

    if not args.no_shutdown:
        subprocess.run(["shutdown", "/s", "/t", "60", "/c", "Training saved. Shutting down in 60 s (cancel: shutdown /a)"])
        print("shutting down in 60 s. To cancel, run:  shutdown /a")


if __name__ == "__main__":
    sys.exit(main())
