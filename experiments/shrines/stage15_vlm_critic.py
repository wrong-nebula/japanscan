#!/usr/bin/env python3
"""Stage-1.5 Multimodal 5-Panel VLM Critic (Automated Visual-QA Gate).

Renders a standardized 5-panel diagnostic card for each Stage-1 candidate:
  [1] Pre-war map (kjmapw / Kanto_Rapid)
  [2] Modern GSI Standard map (exposes dashed trails, forestry roads, extant symbols)
  [3] 1 m Bare-Earth LiDAR Red Relief (dem1a_png@z17)
  [4] 1961-69 historical aerial (ort_old10 — exposes open riverbeds / cleared floodplains)
  [5] Modern orthophoto (seamlessphoto)

Evaluates each card against strict class-specific binary checklists distilled from Waves 5-9
human visual QA, splitting candidates into:
  - `passed`         -> high-precision shortlist ready for final human QA
  - `hard_negatives` -> structured rejects (`qa_status: "FAIL"`) ready for R11/R12 retraining

Usage:
  # Render 5-panel cards only (no API key required):
  python3 experiments/shrines/stage15_vlm_critic.py --input data/work/coverage/runs/pilot1/verified.json \
      --out-dir data/work/stage15_pilot1 --render-only

  # Run live Gemini VLM critic (requires GEMINI_API_KEY):
  python3 experiments/shrines/stage15_vlm_critic.py --input data/work/coverage/runs/pilot1/verified.json \
      --out-dir data/work/stage15_pilot1 --provider gemini --model gemini-2.5-flash
"""
from __future__ import annotations

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
import os
from pathlib import Path
import sys
import threading
import time
from typing import Any
import urllib.request

from PIL import Image, ImageDraw
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

CLASS_RUBRICS: dict[str, str] = {
    "burial_mound": (
        "TARGET: Sub-canopy circular or keyhole earthen burial mound (kofun).\n"
        "PASS requires: (1) distinct closed circular/oval/keyhole dome in 1 m LiDAR isolated on a flat terrace, "
        "plain, or cleanly necked spur; (2) NOT a natural 2- or 3-way dendritic ridge-junction knob; "
        "(3) NOT in Hokkaido (anachronistic); (4) NO dashed footpath, road, modern cut, or DEM striping in the reticle."
    ),
    "castle_ruin": (
        "TARGET: Sub-canopy Sengoku mountain castle (yamajiro) earthwork.\n"
        "PASS requires: (1) a distinct flattened or stepped summit/spur platform (kuruwa) with steep carved edge "
        "scarps (kirigishi) OR transverse ridge-cut trench (horikiri) OR multi-tier stepped terrace flight visible in 1 m LiDAR; "
        "note that small Sengoku fortresses often show a flat summit pad + sharp encircling scarp even if outer moats are subtle at 1 m; "
        "(2) NOT an unmodified rounded peak, continuous sharp ridge crest, modern forestry road cut, or tea/orchard plantation; "
        "(3) NO severe DEM scanline striping or upsampled 5 m ripples."
    ),
    "shrine_torii": (
        "TARGET: Vanished pre-war shrine (torii glyph on historical map, gone today).\n"
        "PASS requires: (1) unambiguous printed torii glyph in panel 1 center reticle — NOT kanji strokes (e.g. 布/松), "
        "contour bends, or trail junctions; (2) absent from modern GSI std map (panel 2); "
        "(3) plausible surviving ridge-spur pad, stone stair approach, or remnant grove in panels 3-5."
    ),
    "temple_manji": (
        "TARGET: Vanished pre-war temple (manji glyph on historical map, gone today).\n"
        "PASS requires: (1) unambiguous printed manji glyph in panel 1 center reticle; "
        "(2) absent from modern GSI std map (panel 2); "
        "(3) plausible flat cut terrace or forested ruin in 1 m LiDAR (panel 3) with no modern building."
    ),
    "mine_quarry": (
        "TARGET: Pre-war mine portal / adit (crossed-picks glyph on historical map, abandoned today).\n"
        "PASS requires: (1) unambiguous printed crossed-picks glyph in panel 1 center reticle — NOT kanji strokes (久/努/各) "
        "or oblique road X-junctions; (2) visible portal bench cut, sunken shaft pit, or spoil fan in 1 m LiDAR (panel 3)."
    ),
    "linear_earthwork": (
        "TARGET: Ancient highway holloway (horiwarimichi), rampart, or forestry-rail bench.\n"
        "PASS requires: (1) straight or smooth constant-grade artificial linear trench/embankment in 1 m LiDAR; "
        "(2) NOT a natural sinuous V-shaped dendritic drainage gully; "
        "(3) NOT a mapped modern GSI footpath, forestry skid road, or DEM grid seam."
    ),
    "haison_industrial": (
        "TARGET: Vanished mountain hamlet (haison) or historic kiln/ironworks.\n"
        "PASS requires: (1) >=3 solid black rectangular house-block symbols on the pre-war map (NOT slope hachures or "
        "conifer ticks) AND 0 modern buildings in panels 2 & 5; "
        "(2) visible stepped stone house pads in 1 m LiDAR; (3) NOT an open valley riverbed in 1961-69 ort_old10 (panel 4)."
    ),
    "megalith_iwakura": (
        "TARGET: Sub-canopy sacred megalith / granite tor (iwakura).\n"
        "PASS requires: (1) ultra-steep (>45 deg), sharp micro-pinnacle or crag protruding from a smoother hillside in 1 m LiDAR; "
        "(2) NOT a smooth natural spur-end knoll, ridge junction, or GDAL grid seam."
    ),
}

SYSTEM_PROMPT = """You are a strict archaeological remote-sensing QA inspector for Japan.
You are given a 5-panel image centered on a candidate site (reticle marks the target center):
  Panel 1: Pre-war historical map (or GSI std fallback)
  Panel 2: Modern GSI standard topographic map
  Panel 3: 1 m Bare-Earth Airborne LiDAR Red Relief (RRIM)
  Panel 4: 1961-1969 historical aerial orthophoto (ort_old10)
  Panel 5: Modern orthophoto (seamlessphoto)

Your job is to MAXIMIZE PRECISION: reject any false positive caused by natural dendritic ridges/gullies,
DEM striping/upsampling artifacts, mapped dashed footpaths or forestry roads, open riverbeds/floodplains in 1961-69,
or kanji strokes/slope hachures misread as map symbols. When in doubt, FAIL.

Respond with valid JSON ONLY matching this exact schema:
{
  "verdict": "PASS" | "FAIL",
  "confidence": 0.0-1.0,
  "checks": {
    "mapped_trail_or_road_in_reticle": true | false,
    "dem_artifact_or_striping": true | false,
    "natural_ridge_or_gully": true | false,
    "open_riverbed_or_modern_disturbance": true | false,
    "clear_anthropogenic_signature": true | false
  },
  "reason": "One concise sentence explaining the exact visual evidence."
}
"""


def build_prompt(cand: dict[str, Any]) -> str:
    cls = str(cand.get("predicted_class") or cand.get("prior_cls") or cand.get("kind") or "burial_mound").lower()
    rubric = CLASS_RUBRICS.get(cls, CLASS_RUBRICS["burial_mound"])
    lat = float(cand.get("lat", 0.0))
    lon = float(cand.get("lon", 0.0))
    pref = cand.get("prefecture") or cand.get("pref") or "unknown"
    code = cand.get("code") or cand.get("id") or f"{lat:.4f},{lon:.4f}"
    return (
        f"Candidate: {code}\n"
        f"Predicted class: {cls}\n"
        f"Location: {lat:.5f} N, {lon:.5f} E (prefecture: {pref})\n\n"
        f"{rubric}\n\n"
        "Inspect all 5 panels carefully and return ONLY the JSON verdict object."
    )


def _draw_reticle_and_label(im: Image.Image, label: str) -> Image.Image:
    out = im.convert("RGB").resize((240, 240), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(out)
    cx, cy, r = 120, 120, 26
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 220, 40), width=2)
    d.line((cx - r - 8, cy, cx - r + 4, cy), fill=(255, 220, 40), width=2)
    d.line((cx + r - 4, cy, cx + r + 8, cy), fill=(255, 220, 40), width=2)
    d.line((cx, cy - r - 8, cx, cy - r + 4), fill=(255, 220, 40), width=2)
    d.line((cx, cy + r - 4, cx, cy + r + 8), fill=(255, 220, 40), width=2)
    d.rectangle((0, 0, 240, 22), fill=(15, 23, 42))
    d.text((6, 4), label, fill=(248, 250, 252))
    return out


def _lookup_kj_candidates(kj_index: dict[str, Any], lat: float, lon: float) -> list[tuple[str, str]]:
    """Return ordered list of pre-war kjmapw (region, epoch) pairs covering (lat, lon)."""
    out: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    if not isinstance(kj_index, dict):
        return out
    for preferred in (("2man", "00"), ("01", "02")):
        for rf, eps in kj_index.items():
            if not isinstance(eps, list):
                continue
            for e in eps:
                ep = str(e.get("ep", ""))
                if ep in preferred and (rf, ep) not in seen:
                    for sh in e.get("sheets", []):
                        _, la0, la1, lo0, lo1 = sh[:5]
                        if la0 <= lat <= la1 and lo0 <= lon <= lo1:
                            out.append((str(rf), ep))
                            seen.add((rf, ep))
                            break
    return out


def _render_rrim_numpy(elev: np.ndarray, cell_m: float = 1.25) -> np.ndarray:
    """Chiba-style Red Relief Image Map (slope saturation in red + openness ridge/valley shading)."""
    from scipy.ndimage import gaussian_filter

    z = np.asarray(elev, dtype=np.float64)
    gy, gx = np.gradient(gaussian_filter(z, 0.7), cell_m)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))
    diff = (z - gaussian_filter(z, 3.0)) + 0.5 * (z - gaussian_filter(z, 9.0))
    gray = np.clip(0.56 + diff / 8.5, 0.08, 0.96)
    red_sat = np.clip(slope_deg / 42.0, 0.0, 1.0)
    r = np.clip(gray + 0.36 * red_sat * (1.0 - gray * 0.45), 0.0, 1.0)
    g = np.clip(gray * (1.0 - 0.72 * red_sat), 0.0, 1.0)
    b = np.clip(gray * (1.0 - 0.78 * red_sat), 0.0, 1.0)
    return (np.stack([r, g, b], axis=-1) * 255.0).astype(np.uint8)


def render_5panel_card(store: Any, cand: dict[str, Any], kj_index: dict[str, Any]) -> Image.Image:
    """Render a 1248x286 5-panel visual QA card purely from LightTileStore or RAMTileStore."""
    la, lo = float(cand["lat"]), float(cand["lon"])

    # Panel 1: Historical map with multi-epoch fallback (2man -> 00 -> 01 -> 02 -> GSI std)
    hist_arr = None
    p1_lbl = "1. No pre-war (GSI std)"
    for rf, ep in _lookup_kj_candidates(kj_index, la, lo):
        def hist_url(z, x, y, _rf=rf, _ep=ep):
            tms_y = (1 << z) - y - 1
            return f"https://ktgis.net/kjmapw/kjtilemap/{_rf}/{_ep}/{z}/{x}/{tms_y}.png"
        arr = store.crop_xyz_rgb(hist_url, la, lo, 16, 240)
        # Accept first epoch that actually returned non-blank pixels
        if arr is not None and float(np.std(arr)) > 4.0 and float(np.mean(arr)) > 5.0:
            hist_arr = arr
            p1_lbl = f"1. Pre-war ({rf}/{ep})"
            break
    if hist_arr is None:
        hist_arr = store.crop_xyz_rgb(
            lambda z, x, y: f"https://cyberjapandata.gsi.go.jp/xyz/std/{z}/{x}/{y}.png", la, lo, 16, 240
        )

    # Panel 2: Modern GSI standard map (z=17 exposes dashed trails & buildings crisply)
    std_arr = store.crop_xyz_rgb(
        lambda z, x, y: f"https://cyberjapandata.gsi.go.jp/xyz/std/{z}/{x}/{y}.png", la, lo, 17, 240
    )
    # Panel 3: 1 m Bare-Earth LiDAR RRIM
    elev, cov = store.fetch_dem1a_grid(la, lo, span_m=240.0, out_n=240)
    if elev is not None:
        rrim_arr = _render_rrim_numpy(elev, cell_m=1.0)
    else:
        rrim_arr = np.full((240, 240, 3), 40, dtype=np.uint8)
    # Panel 4: 1961-69 ort_old10 historical aerial
    old_arr = store.crop_xyz_rgb(
        lambda z, x, y: f"https://cyberjapandata.gsi.go.jp/xyz/ort_old10/{z}/{x}/{y}.png", la, lo, 16, 240
    )
    # Panel 5: Modern orthophoto
    ort_arr = store.crop_xyz_rgb(
        lambda z, x, y: f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg", la, lo, 17, 240
    )

    panels = [
        _draw_reticle_and_label(Image.fromarray(hist_arr), p1_lbl),
        _draw_reticle_and_label(Image.fromarray(std_arr), "2. Modern GSI std"),
        _draw_reticle_and_label(Image.fromarray(rrim_arr), f"3. 1m LiDAR RRIM (cov={cov:.2f})"),
        _draw_reticle_and_label(Image.fromarray(old_arr), "4. 1961-69 ort_old10"),
        _draw_reticle_and_label(Image.fromarray(ort_arr), "5. Modern Ortho"),
    ]

    gap = 8
    header_h = 30
    w = len(panels) * 240 + (len(panels) + 1) * gap
    h = header_h + 240 + gap * 2
    canvas = Image.new("RGB", (w, h), (15, 23, 42))
    d = ImageDraw.Draw(canvas)
    cls = cand.get("predicted_class") or cand.get("prior_cls") or cand.get("kind") or "unknown"
    code = cand.get("code") or f"{la:.4f},{lo:.4f}"
    d.text((10, 7), f"{code}  |  class={cls}  |  {la:.5f}N, {lo:.5f}E", fill=(226, 232, 240))
    for i, pan in enumerate(panels):
        canvas.paste(pan, (gap + i * (240 + gap), header_h + gap))
    return canvas


def _image_to_b64_jpeg(im: Image.Image) -> str:
    buf = BytesIO()
    im.convert("RGB").save(buf, format="JPEG", quality=88)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _parse_json_lenient(txt: str) -> dict[str, Any]:
    s = txt.strip()
    if s.startswith("```"):
        s = s.split("\n", 1)[1] if "\n" in s else s[3:]
        if s.endswith("```"):
            s = s[:-3]
        s = s.strip()
    i, j = s.find("{"), s.rfind("}")
    if i >= 0 and j > i:
        s = s[i : j + 1]
    return json.loads(s)


def call_vlm_gemini(im: Image.Image, prompt: str, model: str, api_key: str) -> dict[str, Any]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    payload = {
        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{
            "parts": [
                {"text": prompt},
                {"inlineData": {"mimeType": "image/jpeg", "data": _image_to_b64_jpeg(im)}},
            ]
        }],
        "generationConfig": {
            "temperature": 0.0,
            "responseMimeType": "application/json",
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    txt = body["candidates"][0]["content"]["parts"][0]["text"]
    return _parse_json_lenient(txt)


def call_vlm_openai(
    im: Image.Image,
    prompt: str,
    model: str,
    api_key: str,
    base_url: str,
    reasoning_effort: str = "",
) -> dict[str, Any]:
    url = base_url.rstrip("/") + "/chat/completions"
    b64 = _image_to_b64_jpeg(im)
    payload: dict[str, Any] = {
        "model": model,
        "temperature": 0.0,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                ],
            },
        ],
    }
    if reasoning_effort:
        payload["reasoning"] = {"effort": reasoning_effort}
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "JapanScanResearch/1.0",
        },
        method="POST",
    )
    timeout_s = 180 if reasoning_effort else 60
    with urllib.request.urlopen(req, timeout=timeout_s) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    msg = body["choices"][0]["message"]
    txt = msg.get("content") or ""
    if not txt.strip() and msg.get("reasoning"):
        txt = str(msg["reasoning"])
    return _parse_json_lenient(txt)


def load_candidates(path: Path) -> list[dict[str, Any]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return raw
    for k in ("candidates", "verified", "vanished_candidates", "hard_negatives", "items"):
        if isinstance(raw.get(k), list):
            return raw[k]
    raise ValueError(f"Unsupported candidate JSON structure in {path}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage-1.5 Multimodal 5-Panel VLM Critic")
    ap.add_argument("--input", type=Path, required=True, help="Stage-1 candidate JSON file")
    ap.add_argument("--out-dir", type=Path, required=True, help="Output directory for cards & verdicts")
    ap.add_argument("--provider", choices=("gemini", "openai"), default="gemini")
    ap.add_argument("--model", default="gemini-2.5-flash")
    ap.add_argument("--openai-base-url", default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    ap.add_argument("--reasoning-effort", default="", help="Optional OpenRouter/OpenAI reasoning effort (e.g. high, xhigh)")
    ap.add_argument("--min-confidence", type=float, default=0.65, help="Minimum confidence required for PASS")
    ap.add_argument("--threads", type=int, default=6, help="Parallel worker threads for card render + VLM calls")
    ap.add_argument("--render-only", action="store_true", help="Render 5-panel cards without calling VLM API")
    ap.add_argument("--skip-deterministic-veto", action="store_true", help="Do not run precision_vetoes pre-filter")
    ap.add_argument("--limit", type=int, default=0, help="Process at most N candidates (0 = all)")
    args = ap.parse_args()

    from precision_vetoes import LightTileStore, run_live_precision_vetoes

    cands = load_candidates(args.input)
    if args.limit > 0:
        cands = cands[: args.limit]

    args.out_dir.mkdir(parents=True, exist_ok=True)
    cards_dir = args.out_dir / "cards"
    cards_dir.mkdir(exist_ok=True)

    kj_index = json.loads((HERE / "kjmap_index.json").read_text(encoding="utf-8"))
    store = LightTileStore(max_items=3200)

    api_key = ""
    if not args.render_only:
        env_var = "GEMINI_API_KEY" if args.provider == "gemini" else "OPENAI_API_KEY"
        api_key = os.environ.get(env_var, "").strip()
        if not api_key:
            raise SystemExit(f"Set {env_var} or pass --render-only")

    print_lock = threading.Lock()
    t0 = time.time()

    def _process_one(item: tuple[int, dict[str, Any]]) -> tuple[str, dict[str, Any]]:
        idx, c = item
        rec = dict(c)
        la, lo = float(rec["lat"]), float(rec["lon"])
        cls = str(rec.get("predicted_class") or rec.get("prior_cls") or rec.get("kind") or "burial_mound")
        code = str(rec.get("code") or f"S15-{idx:04d}")
        rec["code"] = code

        if not args.skip_deterministic_veto:
            vres = run_live_precision_vetoes(
                store, la, lo, cls, prefecture=rec.get("prefecture") or rec.get("pref")
            )
            rec["precision_veto"] = vres.to_dict()
            if not vres.passed:
                rec["qa_status"] = "FAIL"
                rec["qa_note"] = "Stage-1.5 deterministic veto: " + "; ".join(vres.reasons)
                with print_lock:
                    print(f"[{idx}/{len(cands)}] VETO  {code} -> {rec['qa_note']}", flush=True)
                return "FAIL", rec

        card = render_5panel_card(store, rec, kj_index)
        card_path = cards_dir / f"{idx:04d}_{code.replace('/', '_')}.jpg"
        card.save(card_path, format="JPEG", quality=88)
        rec["stage15_card"] = card_path.name

        if args.render_only:
            with print_lock:
                print(f"[{idx}/{len(cands)}] RENDER {code} -> {card_path.name}", flush=True)
            return "PASS", rec

        prompt = build_prompt(rec)
        verdict = None
        last_err = None
        for attempt in range(3):
            try:
                if args.provider == "gemini":
                    verdict = call_vlm_gemini(card, prompt, args.model, api_key)
                else:
                    verdict = call_vlm_openai(
                        card, prompt, args.model, api_key, args.openai_base_url,
                        reasoning_effort=args.reasoning_effort,
                    )
                break
            except Exception as e:
                last_err = e
                time.sleep(1.5 * (attempt + 1))
        if verdict is None:
            rec["qa_status"] = "ERROR"
            rec["qa_note"] = f"Stage-1.5 VLM error: {last_err}"
            with print_lock:
                print(f"[{idx}/{len(cands)}] ERR   {code} -> {last_err}", flush=True)
            return "FAIL", rec

        rec["vlm_critic"] = verdict
        v_str = str(verdict.get("verdict", "FAIL")).upper()
        conf = float(verdict.get("confidence", 0.0))
        checks = verdict.get("checks") or {}
        any_bad_flag = any(
            bool(checks.get(k))
            for k in (
                "mapped_trail_or_road_in_reticle",
                "dem_artifact_or_striping",
                "natural_ridge_or_gully",
                "open_riverbed_or_modern_disturbance",
            )
        )
        if v_str == "PASS" and conf >= args.min_confidence and not any_bad_flag:
            rec["qa_status"] = "STAGE15_PASS"
            with print_lock:
                print(f"[{idx}/{len(cands)}] PASS  {code} (conf={conf:.2f}) -> {verdict.get('reason', '')}", flush=True)
            return "PASS", rec
        rec["qa_status"] = "FAIL"
        rec["qa_note"] = f"Stage-1.5 VLM FAIL (conf={conf:.2f}): {verdict.get('reason', '')}"
        with print_lock:
            print(f"[{idx}/{len(cands)}] FAIL  {code} (conf={conf:.2f}) -> {verdict.get('reason', '')}", flush=True)
        return "FAIL", rec

    indexed = list(enumerate(cands, 1))
    if args.threads > 1:
        with ThreadPoolExecutor(max_workers=args.threads) as ex:
            results = list(ex.map(_process_one, indexed))
    else:
        results = [_process_one(it) for it in indexed]

    passed = [r for status, r in results if status == "PASS"]
    hard_negatives = [r for status, r in results if status != "PASS"]

    summary = {
        "input": str(args.input.name),
        "total": len(cands),
        "passed": len(passed),
        "rejected": len(hard_negatives),
        "retention_rate": round(len(passed) / max(1, len(cands)), 4),
        "render_only": bool(args.render_only),
        "elapsed_s": round(time.time() - t0, 1),
    }
    (args.out_dir / "stage15_passed.json").write_text(
        json.dumps({"summary": summary, "candidates": passed}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (args.out_dir / "stage15_hard_negatives.json").write_text(
        json.dumps({"summary": summary, "hard_negatives": hard_negatives}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
