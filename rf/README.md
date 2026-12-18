# RF embedded scripts — auto-tailored, config-only

By Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT. Emulator substitute,
SIMULATED data, **not real hardware**, `external_actions_enabled=false`.
Nothing here transmits, opens a radio, or validates clinical/RF
regulatory compliance.

## Layout
- `templates/` — `device_config.h/.py/.json.tmpl`, the single template set
  every device config is tailored from.
- `generated/` — tailored output per device (PhysioD, Macro, Macro2+stim):
  C header, Python module, JSON. **Do not hand-edit** — regenerate.
- `embedded/` — `rf_link_stub.h/.c`, completed embedded stub: in-memory
  packet framing + CRC-8, `rf_link_transmit()` always `RF_LINK_DISABLED`.

## Regenerate / verify
```bash
python3 scripts/auto_tailor.py            # all devices -> rf/generated/
python3 scripts/auto_tailor.py --device Macro
python3 scripts/auto_tailor.py --check    # CI gate: stale/missing -> exit 1
```

## Tailoring rules
One profile table in `scripts/auto_tailor.py` is the source of truth:
channels, sample rate, band, ADC, gain, CMRR, and stim limits (Macro2+stim
only; record-only devices tailor stim values to 0 / `STIM_CAPABLE 0`).
Each generated file carries the profile SHA-256 so drift is detectable.

RF profile values — region, channel plan, TX power cap — are **UNSET
placeholders**, never guessed. Supply measured/licensed values before any
real-radio work; `tx_enabled=false` / `THERMO_RF_TX_ENABLED 0` stays hard
in every generated file until then.
