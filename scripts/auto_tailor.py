#!/usr/bin/env python3
"""Auto-tailoring source-code generator — RF embedded config per device.

Generates tailored embedded configuration (C header, Python module, JSON)
for each substituted front end (PhysioD / Macro / Macro2+stim) from the
templates in rf/templates/. "Tailoring" = filling every device-specific
value (channels, sample rate, band, gain, stim limits, RF link profile)
from one profile table, so no hand-edited per-device copies drift apart.

Boundaries, always: config generation only. This script transmits
nothing, opens no radio, and every generated RF profile carries
tx_enabled=false / RF_TX_ENABLED 0. Region, channel plan, and power cap
are UNSET placeholders Erik supplies from measured/licensed values —
never guessed here. Data is SIMULATED, external_actions_enabled=false,
and nothing here validates clinical or RF regulatory compliance.

Usage:
    python3 scripts/auto_tailor.py                 # all devices -> rf/generated/
    python3 scripts/auto_tailor.py --device Macro  # one device
    python3 scripts/auto_tailor.py --check         # verify generated files are current
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = ROOT / "rf" / "templates"
GENERATED_DIR = ROOT / "rf" / "generated"

# One profile table = the single source every tailored file is cut from.
# Stim limits mirror thermo_frontend_emulator.py hardware limits.
PROFILES = {
    "PhysioD": {
        "slug": "physiod", "channels": 16, "differential": True,
        "sample_rate_hz": 7500, "band_low_hz": 0, "band_high_hz": 2000,
        "adc_bits": 24, "lsb_uv": 0.022, "default_gain": 24,
        "cmrr_db": 110, "input_impedance_ohm": 1_000_000_000,
        "stim_capable": False,
        "stim_min_ua": 0, "stim_max_ma": 0, "stim_min_pw_us": 0,
        "stim_max_freq_hz": 0, "compliance_min_v": 0, "compliance_max_v": 0,
    },
    "Macro": {
        "slug": "macro", "channels": 32, "differential": False,
        "sample_rate_hz": 7500, "band_low_hz": 0, "band_high_hz": 2000,
        "adc_bits": 24, "lsb_uv": 0.022, "default_gain": 24,
        "cmrr_db": 110, "input_impedance_ohm": 1_000_000_000,
        "stim_capable": False,
        "stim_min_ua": 0, "stim_max_ma": 0, "stim_min_pw_us": 0,
        "stim_max_freq_hz": 0, "compliance_min_v": 0, "compliance_max_v": 0,
    },
    "Macro2+stim": {
        "slug": "macro2_stim", "channels": 32, "differential": False,
        "sample_rate_hz": 7500, "band_low_hz": 0, "band_high_hz": 2000,
        "adc_bits": 24, "lsb_uv": 0.022, "default_gain": 24,
        "cmrr_db": 110, "input_impedance_ohm": 1_000_000_000,
        "stim_capable": True,
        "stim_min_ua": 1, "stim_max_ma": 15, "stim_min_pw_us": 1,
        "stim_max_freq_hz": 15000, "compliance_min_v": 9, "compliance_max_v": 30,
    },
}

# RF link profile: symbolic placeholders only. tx_enabled is hard False —
# enabling a real radio is Erik's measured/licensed step, never this script's.
RF_PROFILE = {
    "region": "UNSET",              # Erik supplies (e.g. regulatory domain)
    "channel_plan": "UNSET",        # Erik supplies; no frequencies guessed
    "tx_power_cap_dbm": "UNSET",    # Erik supplies from license/datasheet
    "duty_cycle_max_pct": 1,        # conservative placeholder cap
    "tx_enabled": False,
    "link_mode": "CONFIG_ONLY_NO_TRANSMISSION",
}


def profile_for(device: str) -> dict:
    """Full tailored profile for one device (case-insensitive)."""
    for name, prof in PROFILES.items():
        if name.lower() == str(device).strip().lower():
            merged = {"device": name, **prof, **{f"rf_{k}": v for k, v in RF_PROFILE.items()}}
            merged["data_state"] = "SIMULATED"
            merged["external_actions_enabled"] = False
            merged["is_real_hardware"] = False
            return merged
    raise ValueError(f"unknown device {device!r}; choose from {sorted(PROFILES)}")


def _c_bool(v) -> str:
    return "1" if v is True else "0" if v is False else str(v)


def render(device: str) -> dict[str, str]:
    """Render {filename: content} tailored files for one device."""
    p = profile_for(device)
    slug = p["slug"]
    subs = {k: _c_bool(v) for k, v in p.items()}
    subs["slug_upper"] = slug.upper()
    subs["profile_json"] = json.dumps(p, indent=2, sort_keys=True)
    subs["profile_sha256"] = hashlib.sha256(
        json.dumps(p, sort_keys=True).encode()).hexdigest()
    out = {}
    for tmpl_name, out_name in [
        ("device_config.h.tmpl", f"{slug}_config.h"),
        ("device_config.py.tmpl", f"{slug}_config.py"),
        ("device_config.json.tmpl", f"{slug}_config.json"),
    ]:
        text = (TEMPLATE_DIR / tmpl_name).read_text(encoding="utf-8")
        out[out_name] = Template(text).substitute(subs)
    return out


def generate(devices=None, out_dir: Path = GENERATED_DIR) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for device in devices or list(PROFILES):
        for name, content in render(device).items():
            path = out_dir / name
            path.write_text(content, encoding="utf-8")
            written.append(path)
    return written


def check(devices=None, out_dir: Path = GENERATED_DIR) -> list[str]:
    """Names of generated files missing or stale vs current templates."""
    stale = []
    for device in devices or list(PROFILES):
        for name, content in render(device).items():
            path = out_dir / name
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                stale.append(name)
    return stale


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--device", choices=list(PROFILES), help="one device (default: all)")
    ap.add_argument("--out", type=Path, default=GENERATED_DIR)
    ap.add_argument("--check", action="store_true",
                    help="exit 1 if generated files are missing/stale")
    args = ap.parse_args(argv)
    devices = [args.device] if args.device else None
    if args.check:
        stale = check(devices, args.out)
        if stale:
            print(f"STALE/MISSING: {', '.join(stale)} — run auto_tailor.py", file=sys.stderr)
            return 1
        print("auto-tailor check OK: generated configs current, tx_enabled=false")
        return 0
    for path in generate(devices, args.out):
        print(f"tailored -> {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
    print("SIMULATED config only — RF tx_enabled=false, region/channel/power UNSET")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
