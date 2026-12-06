#!/usr/bin/env python3
"""Train Round-12 (`train_multimodal_r12.py`) on a dedicated Google Colab GPU VM and pull back reports.

Usage:
  python3 experiments/shrines/dispatch_r12_colab.py --gpu T4
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import time
import zipfile

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

from workdir import WORK_BASE

COLAB = str(Path.home() / ".local" / "bin" / "colab")
REMOTE_ROOT = "/content/palim_r12"
R12_DIR = WORK_BASE / "r12_train"


def _colab(cfg: Path, *args: str, check: bool = True, timeout: float | None = 900) -> subprocess.CompletedProcess:
    cmd = [COLAB, "--config", str(cfg), *args]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode != 0:
        raise RuntimeError(f"colab {' '.join(args[:2])} failed ({r.returncode}): {(r.stderr or r.stdout)[-800:]}")
    return r


def _usage_cu() -> float | None:
    r = subprocess.run([COLAB, "usage"], capture_output=True, text=True, timeout=60)
    m = re.search(r"Current balance:\s*([\d.]+)", r.stdout)
    return float(m.group(1)) if m else None


def build_r12_bundle(zp: Path) -> None:
    zp.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(HERE.glob("*.py")):
            z.write(p, f"experiments/shrines/{p.name}")
        for p in sorted(HERE.glob("*.json")):
            z.write(p, f"experiments/shrines/{p.name}")
        for p in sorted((REPO_ROOT / "palimpsest").glob("*.py")):
            z.write(p, f"palimpsest/{p.name}")
        for p in sorted((HERE / "colab_outputs").glob("*.json")):
            if p.is_symlink():
                continue
            z.write(p, f"experiments/shrines/colab_outputs/{p.name}")
        for rel in ("data/output/confirmed_human_dataset.json", "data/output/historical_kyuhanzu_catalog.json"):
            fp = REPO_ROOT / rel
            if fp.exists():
                z.write(fp, rel)
        kj = HERE / "kjmap_index.json"
        if kj.exists():
            z.write(kj, "data/work/palim_r6_work/kjmap_index.json")
            z.write(kj, "data/work/kjmap_index.json")
    print(f"[bundle] {zp} ({zp.stat().st_size / 1e6:.1f} MB)", flush=True)


SETUP = f"""
import zipfile, importlib.util, subprocess, sys, os, shutil
root = {REMOTE_ROOT!r}
shutil.rmtree(root, ignore_errors=True)
zipfile.ZipFile('/content/r12_bundle.zip').extractall(root)
need = [m for m in ('numpy', 'scipy', 'PIL', 'torch', 'torchvision', 'sklearn') if importlib.util.find_spec(m) is None]
if need:
    pkgs = {{'PIL': 'pillow', 'sklearn': 'scikit-learn'}}
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q'] + [pkgs.get(m, m) for m in need], check=True)
print('R12_SETUP_OK', sorted(os.listdir(root)), 'installed:', need, flush=True)
"""

RUN = f"""
import os, sys, runpy
os.environ['PALIMPSEST_WORK_BASE'] = {REMOTE_ROOT!r} + '/data/work'
sys.path.insert(0, {REMOTE_ROOT!r} + '/experiments/shrines')
sys.argv = ['train_multimodal_r12.py']
runpy.run_path({REMOTE_ROOT!r} + '/experiments/shrines/train_multimodal_r12.py', run_name='__main__')
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--gpu", default="T4", help="Colab GPU type (T4, L4, A100, or none for CPU)")
    ap.add_argument("--timeout", type=int, default=4500)
    args = ap.parse_args()

    R12_DIR.mkdir(parents=True, exist_ok=True)
    bundle = R12_DIR / "r12_bundle.zip"
    build_r12_bundle(bundle)

    cfg = R12_DIR / "colab_state_r12.json"
    name = "palim-train-r12"
    cu0 = _usage_cu()
    t0 = time.time()
    print(f"start R12 training (gpu={args.gpu}), balance={cu0} CU", flush=True)
    started = False
    try:
        new_args = ["new", "-s", name]
        if args.gpu.lower() != "none":
            new_args += ["--gpu", args.gpu]
        _colab(cfg, *new_args, timeout=900)
        started = True
        print(f"VM up ({time.time() - t0:.0f}s)", flush=True)
        _colab(cfg, "upload", "-s", name, str(bundle), "/content/r12_bundle.zip")
        sr = subprocess.run([COLAB, "--config", str(cfg), "exec", "-s", name, "--timeout", "900"],
                            input=SETUP, capture_output=True, text=True, timeout=1800)
        if "R12_SETUP_OK" not in sr.stdout:
            raise RuntimeError(f"setup failed: {(sr.stderr or sr.stdout)[-800:]}")
        print(sr.stdout.strip().splitlines()[-1], flush=True)

        log_path = R12_DIR / "train_r12.log"
        with log_path.open("w") as lf, subprocess.Popen(
            [COLAB, "--config", str(cfg), "exec", "-s", name, "--timeout", str(args.timeout)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        ) as p:
            p.stdin.write(RUN)
            p.stdin.close()
            for line in p.stdout:
                lf.write(line)
                lf.flush()
                s = line.strip()
                if s:
                    print(s[:240], flush=True)
            rc = p.wait()
        print(f"R12 exec finished rc={rc} in {time.time() - t0:.1f}s", flush=True)

        for remote_rel, local_dst in [
            ("experiments/shrines/colab_outputs/multimodal_r12_eval_report.json",
             HERE / "colab_outputs/multimodal_r12_eval_report.json"),
            ("experiments/shrines/colab_outputs/r12_DualBranch_9cls_metrics.json",
             HERE / "colab_outputs/r12_DualBranch_9cls_metrics.json"),
            ("experiments/shrines/colab_outputs/multimodal_r12_models.pkl.gz",
             HERE / "colab_outputs/multimodal_r12_models.pkl.gz"),
        ]:
            try:
                _colab(cfg, "download", "-s", name, f"{REMOTE_ROOT}/{remote_rel}", str(local_dst))
                print(f"downloaded -> {local_dst} ({local_dst.stat().st_size / 1e6:.2f} MB)", flush=True)
            except Exception as e:
                print(f"download warn ({remote_rel}): {e}", flush=True)
    finally:
        if started:
            r = _colab(cfg, "stop", "-s", name, check=False, timeout=300)
            print(f"VM stopped (rc={r.returncode})", flush=True)
        cu1 = _usage_cu()
        meta = {
            "gpu": args.gpu,
            "elapsed_s": round(time.time() - t0, 1),
            "cu_before": cu0,
            "cu_after": cu1,
            "cu_delta": None if cu0 is None or cu1 is None else round(cu0 - cu1, 3),
        }
        (R12_DIR / "r12_meta.json").write_text(json.dumps(meta, indent=2))
        print("R12 meta:", json.dumps(meta), flush=True)


if __name__ == "__main__":
    main()
