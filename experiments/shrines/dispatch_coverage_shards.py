"""Plan, bundle, launch and merge coverage scans on Google Colab (CPU runtimes via the `colab` CLI).

  python3 dispatch_coverage_shards.py plan   --run pilot1 --status todo_lowland_1m --n 500 --shard-size 250
  python3 dispatch_coverage_shards.py bundle --run pilot1
  python3 dispatch_coverage_shards.py launch --run pilot1 --shard 0      # one VM per shard; run shards in parallel
  python3 dispatch_coverage_shards.py merge  --run pilot1

Everything for a run lives in WORK_BASE/coverage/runs/<run>/. Each shard uses its own `colab --config` state file
so parallel launches don't collide, and the VM is always stopped in a `finally`, even on error or Ctrl-C.
`launch` streams the runner's JSON lines into shard_<k>.jsonl as they arrive; rerunning a shard uploads that file so
the runner skips cells already done. `merge` appends scanned cells to WORK_BASE/coverage/scans/<run>.jsonl, which
`build_coverage_ledger.py` reads to mark cells `scanned_1m_cov`.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import subprocess
import sys
import time
import zipfile

import numpy as np

from workdir import REPO_ROOT, WORK_BASE

SHRINES = Path(__file__).resolve().parent
COV = WORK_BASE / "coverage"
RUNS = COV / "runs"
SCANS = COV / "scans"
COLAB = str(Path.home() / ".local" / "bin" / "colab")
REMOTE_ROOT = "/content/palim"


def run_dir(run: str) -> Path:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,30}", run):
        raise SystemExit("run name: lowercase letters, digits and '-' only")
    d = RUNS / run
    d.mkdir(parents=True, exist_ok=True)
    return d


def already_scanned() -> set[tuple[int, int]]:
    out: set[tuple[int, int]] = set()
    for f in SCANS.glob("*.jsonl"):
        for line in f.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out.add((r["x"], r["y"]))
    return out


# ------------------------------------------------------------------------------------------------ plan
def cmd_plan(a) -> None:
    import pyarrow.parquet as pq

    d = run_dir(a.run)
    t = pq.read_table(COV / "coverage_ledger.parquet", columns=["x15", "y15", "status", "pref"]).to_pydict()
    done = already_scanned()
    idx = [i for i, s in enumerate(t["status"]) if s == a.status and (t["x15"][i], t["y15"][i]) not in done]
    if a.pref:
        want_prefs = {p.strip() for p in a.pref.split(",") if p.strip()}
        idx = [i for i in idx if t["pref"][i] in want_prefs]
    rng = np.random.default_rng(a.seed)
    if a.n and a.n < len(idx):
        # stratified by prefecture, proportional to how many cells each has in this status
        by_pref: dict[str, list[int]] = {}
        for i in idx:
            by_pref.setdefault(t["pref"][i], []).append(i)
        # largest-remainder allocation so the quotas add up to exactly n
        prefs = sorted(by_pref)
        exact = np.array([a.n * len(by_pref[p]) / len(idx) for p in prefs])
        quota = np.floor(exact).astype(int)
        for j in np.argsort(-(exact - quota))[: a.n - int(quota.sum())]:
            quota[j] += 1
        pick: list[int] = []
        for p, k in zip(prefs, quota):
            lst = by_pref[p]
            pick.extend(rng.choice(lst, size=min(int(k), len(lst)), replace=False).tolist())
        idx = pick
    cells = [[int(t["x15"][i]), int(t["y15"][i])] for i in idx]
    rng.shuffle(cells)  # mixes prefectures across shards so every shard is a fair sample
    shards = [cells[k : k + a.shard_size] for k in range(0, len(cells), a.shard_size)]
    for k, sh in enumerate(shards):
        (d / f"cells_{k:03d}.json").write_text(json.dumps(sh))
    meta = {"run": a.run, "status": a.status, "pref": a.pref, "n_cells": len(cells), "shards": len(shards),
            "shard_size": a.shard_size, "seed": a.seed, "by_pref": dict(Counter(t["pref"][i] for i in idx).most_common()),
            "planned_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    (d / "plan.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
    print(json.dumps(meta, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------------------------------------ bundle
BUNDLE_DATA = [
    "experiments/shrines/kjmap_index.json",
    "experiments/shrines/confirmed_human_dataset.json",
    "experiments/shrines/r8_augmented_training_bank.json",
    "viewer/dist/data/historical_kyuhanzu_catalog.json",
]


def cmd_bundle(a) -> None:
    d = run_dir(a.run)
    zp = d / "bundle.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(SHRINES.glob("*.py")):
            z.write(p, f"experiments/shrines/{p.name}")
        for p in sorted((REPO_ROOT / "palimpsest").glob("*.py")):
            z.write(p, f"palimpsest/{p.name}")
        for rel in BUNDLE_DATA:
            z.write(REPO_ROOT / rel, rel)
        for p in sorted((SHRINES / "colab_outputs").glob("wave*_detections.json")):
            z.write(p, f"experiments/shrines/colab_outputs/{p.name}")
        hn = SHRINES / "colab_outputs" / "wave9_hard_negatives_r1.json"
        if hn.exists():
            z.write(hn, f"experiments/shrines/colab_outputs/{hn.name}")
        z.write(REPO_ROOT / "experiments/shrines/kjmap_index.json", "data/work/palim_r6_work/kjmap_index.json")
    print(f"[bundle] {zp} ({zp.stat().st_size / 1e6:.1f} MB)")


# ------------------------------------------------------------------------------------------------ launch
def _colab(cfg: Path, *args: str, check: bool = True, timeout: float | None = 600) -> subprocess.CompletedProcess:
    cmd = [COLAB, "--config", str(cfg), *args]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and r.returncode != 0:
        raise RuntimeError(f"colab {' '.join(args[:2])} failed ({r.returncode}): {(r.stderr or r.stdout)[-600:]}")
    return r


def _usage_cu() -> float | None:
    r = subprocess.run([COLAB, "usage"], capture_output=True, text=True, timeout=60)
    m = re.search(r"Current balance:\s*([\d.]+)", r.stdout)
    return float(m.group(1)) if m else None


SETUP = f"""
import zipfile, importlib.util, subprocess, sys, os, shutil
root = {REMOTE_ROOT!r}
shutil.rmtree(root, ignore_errors=True)
zipfile.ZipFile('/content/bundle.zip').extractall(root)
need = [m for m in ('numpy', 'scipy', 'PIL', 'torch', 'sklearn') if importlib.util.find_spec(m) is None]
if need:
    pkgs = {{'PIL': 'pillow', 'sklearn': 'scikit-learn'}}
    subprocess.run([sys.executable, '-m', 'pip', 'install', '-q'] + [pkgs.get(m, m) for m in need], check=True)
os.makedirs('/content/out', exist_ok=True)
print('SETUP_OK', sorted(os.listdir(root)), 'installed:', need, flush=True)
"""

RUN = f"""
import runpy, sys
sys.argv = ['colab_coverage_runner.py']
_ = runpy.run_path({REMOTE_ROOT!r} + '/experiments/shrines/colab_coverage_runner.py', run_name='__main__')
None
"""


def cmd_launch(a) -> None:
    d = run_dir(a.run)
    k = f"{a.shard:03d}"
    cells = d / f"cells_{k}.json"
    bundle = d / "bundle.zip"
    if not cells.exists() or not bundle.exists():
        raise SystemExit("run `plan` and `bundle` first")
    out_local = d / f"shard_{k}.jsonl"
    cfg = d / f"colab_state_{k}.json"
    name = f"palim-{a.run}-{k}"
    log = (d / f"shard_{k}.launch.log").open("a")

    def note(msg: str) -> None:
        line = f"{time.strftime('%H:%M:%S')} {msg}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    cu0 = _usage_cu()
    t0 = time.time()
    note(f"start shard {k}: {len(json.loads(cells.read_text()))} cells, balance {cu0} CU")
    started = False
    try:
        new_args = ["new", "-s", name] + (["--high-mem"] if a.high_mem else [])
        _colab(cfg, *new_args, timeout=900)
        started = True
        note(f"VM up ({time.time() - t0:.0f}s)")
        _colab(cfg, "upload", "-s", name, str(bundle), "/content/bundle.zip")
        _colab(cfg, "upload", "-s", name, str(cells), "/content/cells.json")
        if out_local.exists() and out_local.stat().st_size:
            _colab(cfg, "upload", "-s", name, str(out_local), "/content/out/shard.jsonl")
            note("uploaded partial results for resume")
        setup_r = subprocess.run([COLAB, "--config", str(cfg), "exec", "-s", name, "--timeout", "900"],
                                 input=SETUP, capture_output=True, text=True, timeout=1800)
        if "SETUP_OK" not in setup_r.stdout:
            raise RuntimeError(f"setup failed: {(setup_r.stderr or setup_r.stdout)[-800:]}")
        note(setup_r.stdout.strip().splitlines()[-1][:200])

        env = [f"COV_CELLS=/content/cells.json", "COV_OUT=/content/out/shard.jsonl",
               f"COV_THREADS={a.threads}", f"COV_DETECTOR={a.detector}",
               f"PALIMPSEST_WORK_BASE={REMOTE_ROOT}/data/work"]
        cmd = [COLAB, "--config", str(cfg), "exec", "-s", name, "--timeout", "900"]
        for e in env:
            cmd += ["--env", e]
        # stream JSON lines straight into the local shard file as they arrive
        seen = set()
        if out_local.exists():
            seen = {ln for ln in out_local.read_text().splitlines() if ln.strip()}
        with out_local.open("a") as fo, subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                                         stderr=subprocess.STDOUT, text=True) as p:
            p.stdin.write(RUN)
            p.stdin.close()
            last_note = time.time()
            for line in p.stdout:
                s = line.strip()
                if s.startswith("{") and s.endswith("}"):
                    if s not in seen:
                        fo.write(s + "\n")
                        fo.flush()
                        seen.add(s)
                    rec = json.loads(s)
                    if rec.get("t") in ("start", "stage", "done") or (rec.get("t") == "progress" and time.time() - last_note > 60):
                        note(s[:300])
                        last_note = time.time()
                elif s:
                    log.write("REMOTE " + s[:500] + "\n")
            rc = p.wait()
        if rc != 0:
            note(f"exec exited {rc}; fetching the VM copy of the output")
        try:
            _colab(cfg, "download", "-s", name, "/content/out/shard.jsonl", str(d / f"shard_{k}.vm.jsonl"))
        except Exception as e:  # streamed copy is still there
            note(f"download skipped: {e}")
    finally:
        if started:
            r = _colab(cfg, "stop", "-s", name, check=False, timeout=300)
            note(f"VM stopped (rc={r.returncode})")
        cu1 = _usage_cu()
        meta = {"shard": a.shard, "elapsed_s": round(time.time() - t0, 1), "cu_before": cu0, "cu_after": cu1,
                "cu_delta_account": None if cu0 is None or cu1 is None else round(cu0 - cu1, 3)}
        (d / f"shard_{k}.meta.json").write_text(json.dumps(meta, indent=2))
        note(f"finished: {meta}")
        log.close()


# ------------------------------------------------------------------------------------------------ merge
def cmd_merge(a) -> None:
    d = run_dir(a.run)
    SCANS.mkdir(parents=True, exist_ok=True)
    cells: dict[tuple[int, int], dict] = {}
    verified, dones, errs = [], [], 0
    for f in sorted(d.glob("shard_*.jsonl")):
        if f.name.endswith(".vm.jsonl"):
            continue
        lines = f.read_text().splitlines()
        vm = f.with_name(f.stem + ".vm.jsonl")
        if vm.exists():
            lines += vm.read_text().splitlines()
        for line in lines:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("t") == "cell":
                if r.get("err"):
                    errs += 1
                    continue  # failed cells stay todo
                cells[(r["x"], r["y"])] = {"x": r["x"], "y": r["y"], "run": a.run, "detector": "w5s2_mound_bailey_v1",
                                           "peaks": len(r.get("peaks", []))}
            elif r.get("t") == "verified":
                verified.append(r)
            elif r.get("t") == "done":
                dones.append(r)
    uniq_v = {(v["lat"], v["lon"]): v for v in verified}
    (SCANS / f"{a.run}.jsonl").write_text("".join(json.dumps(c) + "\n" for c in cells.values()))
    (d / "verified.json").write_text(json.dumps(list(uniq_v.values()), ensure_ascii=False, indent=1))
    metas = [json.loads(m.read_text()) for m in sorted(d.glob("shard_*.meta.json"))]
    summary = {
        "run": a.run, "cells_scanned": len(cells), "cells_failed": errs, "verified_candidates": len(uniq_v),
        "stages": dones, "shard_meta": metas,
        "cu_spent_sum": round(sum(m["cu_delta_account"] or 0 for m in metas), 3),
        "elapsed_s_sum": round(sum(m["elapsed_s"] for m in metas), 1),
    }
    (d / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2))
    print(json.dumps({k: v for k, v in summary.items() if k != "stages"}, ensure_ascii=False, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--run", required=True)
    p.add_argument("--status", default="todo_lowland_1m")
    p.add_argument("--pref", default="")
    p.add_argument("--n", type=int, default=0)
    p.add_argument("--shard-size", type=int, default=250)
    p.add_argument("--seed", type=int, default=1)
    b = sub.add_parser("bundle")
    b.add_argument("--run", required=True)
    l = sub.add_parser("launch")
    l.add_argument("--run", required=True)
    l.add_argument("--shard", type=int, required=True)
    l.add_argument("--threads", type=int, default=12)
    l.add_argument("--detector", default="w5s2_mound_bailey_v1")
    l.add_argument("--high-mem", action="store_true")
    m = sub.add_parser("merge")
    m.add_argument("--run", required=True)
    a = ap.parse_args()
    {"plan": cmd_plan, "bundle": cmd_bundle, "launch": cmd_launch, "merge": cmd_merge}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
