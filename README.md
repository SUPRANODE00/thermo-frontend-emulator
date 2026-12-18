# Thermo Front-End Device Emulator (Substitute) — PhysioD · Macro · Macro2+stim

**By Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT · Real-device emulator substitute — drop-in replacement API, SIMULATED data — does NOT validate clinical safety, is NOT real hardware · `external_actions_enabled=false`**

Browser device-substitute console: https://supranode00.github.io/thermo-frontend-emulator/

## Device-substitute interface (drop-in replacement)
This is a **real-device emulator used as a substitute**: code written against the device interface runs unchanged against the substitute, so integration, closed-loop logic, and limit handling can be developed and tested where no front end is attached. It is **not** real hardware, sends no hardware commands, and its data is **SIMULATED** and labelled as such everywhere. Swapping in a real device later means replacing the substitute object behind the same interface — not rewriting call sites.

```python
from device_substitute import open_device, list_devices
print(list_devices())                 # ['PhysioD', 'Macro', 'Macro2+stim']
dev = open_device("Macro2+stim")      # substitute, data_state='SIMULATED'
dev.connect(); print(dev.status())    # is_real_hardware=False, external_actions_enabled=False
frames = dev.acquire(750, channels=[0, 1])   # SIMULATED micro-volts, 24-bit quantised
report = dev.deliver(train, gate=gate, lock=lock, node="N1", token=tok)  # limits enforced, nothing sent
dev.disconnect()
```
Interface: `connect() / disconnect() / status() / set_gain() / attach() / fail() / heal() / acquire() / deliver() / set_compliance() / set_exhaust() / set_load() / recovery_time_ms()`. See `DEVICE_SUBSTITUTE.md`.

## Front ends (substituted devices)
- **PhysioD** — 16 true-differential channels, 24-bit, 0.022 µV/bit at gain 24 (±0.1875 V; gain 1 → ±2 V), 7.5 kHz, DC–2 kHz single-pole model, 110 dB CMRR (1 V common-mode → ~3.16 µV), ~1 µVrms noise, 1 GΩ input source-impedance loss, lead-off rails the channel (counted explicitly as saturation). Synthetic ECG/respiration/EMG; self-test recovers 5 beats from 5 s of 60 bpm ECG.
- **Macro** — 32 channels, single reference, same recording chain; any stimulation call is refused (no stim hardware).
- **Macro2+stim** — stimulation on any/all 32 channels with hardware limits enforced: 1 µA–15 mA, pulse width ≥1 µs, ≤15 kHz, compliance 9–30 V, pulse must fit in period. Reports compliance limiting (10 mA into 5 kΩ at 30 V → 6 mA delivered), charge per phase, net charge, stim artifact, and "exhausting" recovery shortening (self-test: 63.7 ms → 3.5 ms).

## Safety layering
`deliver()` can sit behind `StimGate` (`thermo_ripple_profile.py`): protocol limits + node-lock fencing token (`thermo_intent_training.py`) are checked before hardware limits. Over-limit and stale-token requests are blocked in the self-test. `run_closed_loop()` maps thermo intents to stim trains through that gate. **Protocol limits in tests are placeholders, not recommendations.**

## Assumptions (parameters — replace with measured values)
PhysioD gain-to-range mapping taken from Macro page; single-pole 2 kHz filter; 10 kΩ resistive electrode load; artifact decay tau and five exhaust settings are placeholders (page gives no resistor values).

## Run
```bash
python3 thermo_frontend_emulator.py --selftest
python3 -m unittest discover -s tests -v
```
Keep `device_substitute.py`, `thermo_frontend_emulator.py`, `thermo_ripple_profile.py`, `thermo_intent_training.py` in one folder. The two dependency modules were created as minimal compatible implementations from the emulator's usage, since no copies were supplied.

## MATLAB Mobile layer (`matlab/`)
Device-substitute detection/sync for phone/tablet (SIMULATED data): `thermo_detect_services.m` discovers PhysioD, Macro, Macro2+stim, Micro2, AnalogDigitalIO, and Summit in a fixed simulated registry (nothing probed); `thermo_sync_timestamps.m` aligns 7.5 kS/s macro with 30 kS/s micro/I/O timelines (exact 4:1, placeholder offset); `thermo_closed_loop_gate.m` is a fail-closed gate placeholder (fencing token → protocol limits, never sends a hardware command). Upload `matlab/` to MATLAB Drive, open `thermo_matlab_mobile_demo.m` in MATLAB Mobile, tap Run — no toolboxes required. See `matlab/README.md`. Substitute only; not wired to real hardware, no hardware commands sent.

## Essentials Global Field Services
Replicated endpoint-hardware/wetware emulator retainment registry (`field_services.py`): global symbolic service nodes, retention policies, health checks, service-potential scoring, hash-chained audit. SIMULATED, no tracking/hardware/network. See `FIELD_SERVICES.md`.

## Auto-tailoring RF embedded scripts + GitHub Actions
`scripts/auto_tailor.py` tailors embedded config per device (C header / Python / JSON in `rf/generated/`, from `rf/templates/`; `--check` drift gate). RF is config-only: `tx_enabled=false`, region/channel/power UNSET placeholders, nothing transmitted; completed embedded stub in `rf/embedded/` (framing + CRC-8, transmit always disabled). GitHub Actions pack (CI/Pages/Release/CodeQL) prepared in `docs/workflows/` — App cannot push `.github/workflows/*`, install steps there. See `AUTO_TAILOR.md`.

## Sponsor & recognition
Sponsorship/recognition inquiries via GitHub Issues. No sponsor is claimed without written confirmation.

MIT License. Attribution: Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT.
