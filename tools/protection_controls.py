"""Generate opt-in protection entities from local Tuya Local diagnostics and confirmed limits.
Offline only. Reads a profile, a diagnostics file and limits; never sends commands.
Usage: python3 tools/protection_controls.py PROFILE LOCAL_DIAGNOSTICS LIMITS OUTPUT
Requires PyYAML. Do not commit diagnostics or the generated private profile.
"""
import base64
import copy
import json
from pathlib import Path
import struct
import sys
import yaml

PROFILE = "tuya_4p_sh45wydgedautxda"
LAYOUT = {17: [3, 4, 5], 18: [1, 3, 4, 8]}


def build(profile, data, limits):
    if data.get("type") != PROFILE or data.get("connected") is not True:
        raise ValueError("Expected connected Tuya Local diagnostics for " + PROFILE)
    if not limits or not isinstance(limits, dict):
        raise ValueError("Provide confirmed limits per DP and code")
    raw = data["cached_state"]
    doc = yaml.safe_load(profile)
    if doc["products"][0]["id"] != "sh45wydgedautxda":
        raise ValueError("Wrong product")
    output = []
    for key, spec in limits.items():
        dp, code = map(int, key.split(":"))
        if dp not in LAYOUT or code not in LAYOUT[dp] or key != f"{dp}:{code}":
            raise ValueError("Unexpected record " + key)
        packed = base64.b64decode(raw[str(dp)], validate=True)
        records = list(struct.iter_unpack(">BBH", packed))
        if [r[0] for r in records] != LAYOUT[dp] or any(r[1] not in (0, 1) for r in records):
            raise ValueError("Unexpected local record order or mode")
        index = LAYOUT[dp].index(code)
        _, mode, current = records[index]
        lo, hi, step = spec["min"], spec["max"], spec["step"]
        if not all(type(v) is int for v in (lo, hi, step, spec["current"], spec["mode"])):
            raise ValueError("Use integer raw units")
        if not (0 <= lo <= current <= hi <= 65535 and 0 < step <= hi-lo
                and (current-lo) % step == 0 and lo % step == 0 and (hi-lo) % step == 0
                and (current, mode) == (spec["current"], spec["mode"])):
            raise ValueError("Check limits, step, mode and local threshold: " + key)
        for suffix, platform, field, bits in [
            ("threshold", "number", "value", "0000FFFF"),
            ("response", "select", "option", "00FF0000"),
        ]:
            mask = "00000000"*index + bits + "00000000"*(len(records)-1-index)
            source, = [e for e in doc["entities"] if e["entity"] == "sensor"
                       and e["dps"][0]["id"] == dp and e["dps"][0].get("mask") == mask
                       and e["name"].endswith(suffix)]
            entity = copy.deepcopy(source)
            entity.update(entity=platform, category="config", hidden=True)
            sensor, guard = entity["dps"]
            if guard["name"] != "available" or guard["id"] != dp:
                raise ValueError("Missing layout guard")
            sensor["name"] = field
            if platform == "number":
                entity["mode"] = "box"
                sensor.update(range={"min": lo, "max": hi}, mapping=[{"step": step}])
            output.append(entity)
    return profile.rstrip()+"\n# Explicitly configured local controls\n"+yaml.safe_dump(output,sort_keys=False)


if __name__ == "__main__":
    src, diag, bounds, dest = map(Path, sys.argv[1:])
    result = build(src.read_text(), json.loads(diag.read_text())["data"], json.loads(bounds.read_text()))
    yaml.safe_load(result)
    with dest.open("x", encoding="utf-8") as file:
        file.write(result)
