import json
from src import layers

def aggregate(results):
    counts = {"consistent": 0, "inconsistent": 0, "unknown": 0}
    inconsistent_layers = []
    unknown_layers = []
    for r in results:
        status = r["status"]
        counts[status] += 1
        if status == "inconsistent":
            inconsistent_layers.append(r["layer"])
        elif status == "unknown":
            unknown_layers.append(r["layer"])
    if not results:
        verdict = "inconclusive"
    elif any(r["status"] == "inconsistent" for r in results):
        verdict = "inconsistent"
    elif any(r["status"] == "unknown" for r in results):
        verdict = "inconclusive"
    else:
        verdict = "consistent"
    return {
        "verdict": verdict,
        "counts": counts,
        "inconsistent_layers": inconsistent_layers,
        "unknown_layers": unknown_layers,
    }

def run_audit(observation):
    layer_funcs = [
        ("timezone", layers.check_timezone,
         (observation.get("declared_offset_min"),
          observation.get("exit_offset_min"),
          observation.get("tolerance_min", 60))),
        ("locale", layers.check_locale,
         (observation.get("declared_language"),
          observation.get("exit_region"),
          observation.get("region_languages"))),
        ("webrtc", layers.check_webrtc,
         (observation.get("webrtc_addresses"),
          observation.get("exit_address"))),
        ("dns", layers.check_dns,
         (observation.get("dns_resolver_region"),
          observation.get("exit_region"),
          observation.get("dns_resolver_is_local"))),
        ("version", layers.check_version,
         (observation.get("claimed_major"),
          observation.get("observed_major"))),
    ]
    results = [func(*args) for _, func, args in layer_funcs]
    agg = aggregate(results)
    return {"layers": results, **agg}
