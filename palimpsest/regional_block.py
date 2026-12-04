"""Scan a projected Shizuoka core with survey returns on both sides of tile seams."""
import gzip
import json
import sys
import time
from pathlib import Path

import numpy as np

from palimpsest.coverage import context_density, coverage_codes
from palimpsest.detector import detect_candidates
from palimpsest.lidar import _peak_rss_gb, stream_study_zone
from palimpsest.provenance import confirm_raw_ground


def scan(folder, job):
    start = time.monotonic()
    x, y, east, north = job["bounds"]
    halo = 50
    padded = [x-halo, y-halo, east+halo, north+halo]
    (folder/"study_zone.json").write_text(json.dumps(dict(bounds_epsg6676=padded, epsg=6676)))
    grid = stream_study_zone(folder, chunk_size_m=300, halo_m=50)
    found = detect_candidates(grid.dtm, grid.chm, grid.rho_gnd, {}, x0=grid.x0, y0=grid.y0, dx=grid.dx)
    confirm_raw_ground(found, grid, folder)
    mean = context_density(grid.rho_gnd, grid.dx)
    codes = coverage_codes(grid.rho_gnd, mean)
    leads = []
    for c in found.survivors:
        if x <= c.x_6676 < east and y <= c.y_6676 < north:
            i = int((c.y_6676-grid.y0)/grid.dx)
            j = int((c.x_6676-grid.x0)/grid.dx)
            if codes[i,j] == 0:
                raise ValueError("Survivor inside blackout")
            leads.append(dict(type="Feature", geometry=dict(type="Point", coordinates=[c.lon, c.lat]),
                properties=dict(id=job["id"]+"-"+c.candidate_id, morphology=c.morphology,
                x=c.x_6676, y=c.y_6676, wall_height_m=c.wall_height_m, scarp_slope_deg=c.scarp_slope_deg,
                mean_footprint_density=c.mean_rho_gnd, context_density=float(mean[i,j]),
                coverage_code=int(codes[i,j]), q_value=c.q_value, raw_check=c.historical_notes.split("Elevation-confirming ")[-1])))
    pad = int(halo/grid.dx)
    core = codes[pad:-pad,pad:-pad][::-1]
    assert core.size*grid.dx**2 == (east-x)*(north-y)
    counts = np.bincount(core.ravel(),minlength=6).tolist()
    with gzip.open(folder/"coverage.gz","wb", compresslevel=4) as dst:
        dst.write(core.tobytes())
    peak = _peak_rss_gb()*1024**3/1e9
    if peak >= 4:
        raise MemoryError(f"Peak RSS {peak} GB")
    return dict(block=job["id"], bounds=job["bounds"], cells_by_code=counts, leads=leads,
                scan_s=time.monotonic()-start, peak_decimal_gb=peak)


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    summary = scan(folder, json.loads((folder/"job.json").read_text()))
    (folder/"result.json").write_text(json.dumps(summary,allow_nan=False))
