"""Cross-check the 21 Track T2 Stage-1.5 mountain castle candidates against:
  1. GSI Reverse Geocoder (muniCd + lv01Nm locality)
  2. Nominatim Reverse Geocoding (prefecture, city, oaza)
  3. Wikidata SPARQL (nearby castles, fortifications, ruins, peaks within 1.5 km)
  4. OpenStreetMap Overpass (historic/castle/ruins/peak/named features within 1.0 km)
  5. Existing Palimpsest catalog distance check

Outputs `data/output/t2_steep_yamajiro_crosscheck.json`.
"""
from __future__ import annotations

import json
import math
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IN_PATH = ROOT / "data" / "output" / "t2_steep_yamajiro_stage15_discoveries.json"
CAT_PATH = ROOT / "data" / "output" / "historical_kyuhanzu_catalog.json"
OUT_PATH = ROOT / "data" / "output" / "t2_steep_yamajiro_crosscheck.json"

UA = "PalimpsestJapanScan/1.0 (archaeology-crosscheck)"


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(a)))


def fetch_json(url: str, data: bytes | None = None, headers: dict | None = None, timeout: int = 25) -> dict | list | None:
    hdrs = {"User-Agent": UA, "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return {"_error": str(e)}


def gsi_reverse(lat: float, lon: float) -> dict:
    url = f"https://mreversegeocoder.gsi.go.jp/reverse-geocoder/LonLatToAddress?lat={lat:.6f}&lon={lon:.6f}"
    res = fetch_json(url)
    if isinstance(res, dict) and "results" in res:
        return res["results"]
    return {"error": res}


def nominatim_reverse(lat: float, lon: float) -> dict:
    url = (
        f"https://nominatim.openstreetmap.org/reverse?format=jsonv2"
        f"&lat={lat:.6f}&lon={lon:.6f}&zoom=16&accept-language=ja,en"
    )
    res = fetch_json(url)
    if isinstance(res, dict) and "address" in res:
        addr = res["address"]
        return {
            "display_name": res.get("display_name", ""),
            "city": addr.get("city") or addr.get("town") or addr.get("village") or addr.get("county") or "",
            "suburb": addr.get("suburb") or addr.get("quarter") or addr.get("neighbourhood") or addr.get("hamlet") or "",
            "province": addr.get("province") or addr.get("state") or "",
        }
    return {"error": res}


def wikidata_nearby(lat: float, lon: float, radius_km: float = 1.5) -> list[dict]:
    sparql = f"""
SELECT ?item ?itemLabel ?itemDescription ?coord ?instLabel WHERE {{
  SERVICE wikibase:around {{
    ?item wdt:P625 ?coord .
    bd:serviceParam wikibase:center "Point({lon:.6f} {lat:.6f})"^^geo:wktLiteral .
    bd:serviceParam wikibase:radius "{radius_km}" .
  }}
  OPTIONAL {{ ?item wdt:P31 ?inst . }}
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "ja,en". }}
}}
LIMIT 40
"""
    url = "https://query.wikidata.org/sparql?format=json&query=" + urllib.parse.quote(sparql)
    res = fetch_json(url, headers={"Accept": "application/sparql-results+json"}, timeout=30)
    if not isinstance(res, dict) or "results" not in res:
        return [{"_error": str(res)}]
    by_qid: dict[str, dict] = {}
    for b in res["results"].get("bindings", []):
        uri = b.get("item", {}).get("value", "")
        qid = uri.rsplit("/", 1)[-1]
        label = b.get("itemLabel", {}).get("value", "")
        desc = b.get("itemDescription", {}).get("value", "")
        inst = b.get("instLabel", {}).get("value", "")
        coord = b.get("coord", {}).get("value", "")
        dist_m = None
        if coord.startswith("Point(") and coord.endswith(")"):
            parts = coord[6:-1].split()
            if len(parts) == 2:
                dist_m = round(haversine_m(lat, lon, float(parts[1]), float(parts[0])), 1)
        if qid not in by_qid:
            by_qid[qid] = {
                "qid": qid,
                "label": label,
                "desc": desc,
                "types": [],
                "dist_m": dist_m,
            }
        if inst and inst not in by_qid[qid]["types"]:
            by_qid[qid]["types"].append(inst)
    out = sorted(by_qid.values(), key=lambda x: x["dist_m"] if x["dist_m"] is not None else 99999)
    return out


def overpass_nearby(candidates: list[dict], radius_m: int = 1000) -> dict[str, list[dict]]:
    """Batch Overpass query for all 21 points at once (polite single request)."""
    lines = ["[out:json][timeout:60];("]
    for c in candidates:
        la, lo = c["lat"], c["lon"]
        lines.append(f'  nwr(around:{radius_m},{la:.6f},{lo:.6f})["historic"];')
        lines.append(f'  nwr(around:{radius_m},{la:.6f},{lo:.6f})["castle_type"];')
        lines.append(f'  nwr(around:{radius_m},{la:.6f},{lo:.6f})["name"~"城|館|砦|郭|古墳|遺跡|山城|番城|城山"];')
        lines.append(f'  node(around:450,{la:.6f},{lo:.6f})["natural"="peak"]["name"];')
    lines.append(");out center tags;")
    query = "\n".join(lines).encode("utf-8")
    endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
    ]
    data = None
    for ep in endpoints:
        res = fetch_json(ep, data=query, headers={"Content-Type": "text/plain"}, timeout=65)
        if isinstance(res, dict) and "elements" in res:
            data = res["elements"]
            break
    out: dict[str, list[dict]] = {c["code"]: [] for c in candidates}
    if not data:
        return {c["code"]: [{"_error": "overpass_failed"}] for c in candidates}

    for el in data:
        tags = el.get("tags", {})
        la = el.get("lat") or el.get("center", {}).get("lat")
        lo = el.get("lon") or el.get("center", {}).get("lon")
        if la is None or lo is None:
            continue
        name = tags.get("name") or tags.get("name:ja") or tags.get("name:en") or ""
        hist = tags.get("historic", "")
        nat = tags.get("natural", "")
        for c in candidates:
            d = haversine_m(c["lat"], c["lon"], float(la), float(lo))
            if d <= radius_m:
                out[c["code"]].append({
                    "osm_id": f"{el.get('type')}/{el.get('id')}",
                    "name": name,
                    "historic": hist,
                    "castle_type": tags.get("castle_type", ""),
                    "natural": nat,
                    "wikipedia": tags.get("wikipedia", ""),
                    "wikidata": tags.get("wikidata", ""),
                    "dist_m": round(d, 1),
                })
    for code in out:
        # deduplicate by osm_id and sort by distance
        seen = {}
        for item in out[code]:
            seen[item["osm_id"]] = item
        out[code] = sorted(seen.values(), key=lambda x: x["dist_m"])
    return out


def classify_registry_status(wd_hits: list[dict], osm_hits: list[dict]) -> tuple[str, str]:
    castle_kw = ("城", "館", "砦", "グスク", "castle", "fort", "yamajiro", "要害", "陣屋", "番城")
    for h in osm_hits:
        if "_error" in h:
            continue
        txt = f"{h.get('name', '')} {h.get('historic', '')} {h.get('castle_type', '')}".lower()
        if h["dist_m"] <= 500 and (h.get("historic") in ("castle", "fort", "ruins", "archaeological_site") or any(k in txt for k in castle_kw)):
            return "KNOWN_IN_OSM", f"{h.get('name') or h.get('historic')} ({h['dist_m']:.0f} m, OSM)"
    for h in wd_hits:
        if "_error" in h:
            continue
        txt = f"{h.get('label', '')} {h.get('desc', '')} {' '.join(h.get('types', []))}".lower()
        if h.get("dist_m") is not None and h["dist_m"] <= 600 and any(k in txt for k in castle_kw):
            return "KNOWN_IN_WIKIDATA", f"{h.get('label')} ({h['dist_m']:.0f} m, {h['qid']})"
    for h in osm_hits:
        if "_error" in h:
            continue
        txt = f"{h.get('name', '')} {h.get('historic', '')}".lower()
        if h["dist_m"] <= 1000 and (h.get("historic") in ("castle", "fort") or any(k in txt for k in castle_kw)):
            return "NEAR_KNOWN_CASTLE", f"{h.get('name')} ({h['dist_m']:.0f} m, OSM)"
    for h in wd_hits:
        if "_error" in h:
            continue
        txt = f"{h.get('label', '')} {h.get('desc', '')} {' '.join(h.get('types', []))}".lower()
        if h.get("dist_m") is not None and h["dist_m"] <= 1500 and any(k in txt for k in castle_kw):
            return "NEAR_KNOWN_CASTLE", f"{h.get('label')} ({h['dist_m']:.0f} m, {h['qid']})"
    return "UNLISTED_IN_OSM_WIKIDATA", "No castle/fort entry within 1.0–1.5 km in OSM/Wikidata"


def main() -> None:
    data = json.loads(IN_PATH.read_text())
    cands = data["candidates"]
    cat = json.loads(CAT_PATH.read_text()).get("vanished_candidates", [])

    print(f"Cross-checking {len(cands)} Track T2 candidates...")
    osm_by_code = overpass_nearby(cands, radius_m=1000)
    print("Overpass batch complete.")

    results = []
    for i, c in enumerate(cands, 1):
        lat, lon = float(c["lat"]), float(c["lon"])
        gsi = gsi_reverse(lat, lon)
        nom = nominatim_reverse(lat, lon)
        time.sleep(1.05)  # Nominatim rate limit: 1 req/s
        wd = wikidata_nearby(lat, lon, radius_km=1.5)
        time.sleep(0.35)
        osm = osm_by_code.get(c["code"], [])

        nearest_cat_m = min(
            (haversine_m(lat, lon, float(x["lat"]), float(x["lon"])) for x in cat if "lat" in x and "lon" in x),
            default=999999.0,
        )
        status, match_summary = classify_registry_status(wd, osm)

        place_parts = [
            c["prefecture"],
            nom.get("city", ""),
            gsi.get("lv01Nm", "") or nom.get("suburb", ""),
        ]
        place_ja = "".join(p for p in place_parts if p and p != "－")

        rec = {
            **c,
            "place_ja": place_ja,
            "gsi_reverse": gsi,
            "nominatim": nom,
            "nearest_catalog_m": round(nearest_cat_m, 1),
            "registry_status": status,
            "registry_match": match_summary,
            "osm_hits": osm[:8],
            "wikidata_hits": wd[:8],
        }
        results.append(rec)
        print(f"[{i:02d}/{len(cands)}] {c['code']} {place_ja} -> {status}: {match_summary}")

    out = {
        "schema": "palimpsest_t2_crosscheck_v1",
        "total": len(results),
        "summary_counts": {
            k: sum(1 for r in results if r["registry_status"] == k)
            for k in sorted({r["registry_status"] for r in results})
        },
        "candidates": results,
    }
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
    print(f"Saved -> {OUT_PATH}")
    print("Summary:", json.dumps(out["summary_counts"], ensure_ascii=False))


if __name__ == "__main__":
    main()
