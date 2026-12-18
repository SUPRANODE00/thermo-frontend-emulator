# Auto-tailoring RF embedded scripts + GitHub Actions pack

By Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT. Emulator substitute,
SIMULATED data, not real hardware, `external_actions_enabled=false`.

## Auto-tailor (`scripts/auto_tailor.py`)
One profile table tailors embedded config per device — PhysioD (16ch
differential), Macro (32ch, record-only), Macro2+stim (32ch, stim limits
1 µA–15 mA / ≥1 µs / ≤15 kHz / 9–30 V compliance) — into C header, Python
module, and JSON under `rf/generated/`, cut from `rf/templates/`. Each file
carries the profile SHA-256; `--check` is the CI drift gate.

RF profile is config-only: `tx_enabled=false`, region / channel plan / TX
power cap are UNSET placeholders Erik supplies from measured/licensed
values — never guessed, nothing transmitted. Embedded stub
`rf/embedded/rf_link_stub.{h,c}` is completed (framing + CRC-8 in memory;
transmit always `RF_LINK_DISABLED`). See `rf/README.md`.

```bash
python3 scripts/auto_tailor.py           # regenerate rf/generated/
python3 scripts/auto_tailor.py --check   # verify current
```

## GitHub Actions (`docs/workflows/`)
CI, Pages, Release, and CodeQL YAML prepared in `docs/workflows/` because
the GitHub App cannot push `.github/workflows/*`. Install steps and the
one-Pages-source warning are in `docs/workflows/README.md`. Nothing runs
until Erik installs them via the web editor or his own clone.
