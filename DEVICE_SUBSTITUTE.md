# Device substitute — drop-in replacement interface

**Real-device emulator used as a substitute · SIMULATED data · NOT real
hardware · no hardware commands · does NOT validate clinical safety ·
`external_actions_enabled=false`**

## What "substitute" means here
Application code is written against a device interface —
`connect / status / acquire / deliver / disconnect`. `open_device()`
returns a substitute front end behind that same interface, so
integration, closed-loop logic, and limit handling run unchanged where
no PhysioD / Macro / Macro2+stim is attached. When real hardware is
available, replace the substitute object behind the interface; call
sites do not change. The substitute never probes, connects to, or
commands real hardware, and every frame/report it returns is
**SIMULATED** data, labelled `data_state="SIMULATED"`,
`is_real_hardware=False`, `hardware_command_sent=False`.

## Interface
```python
from device_substitute import open_device, list_devices
from thermo_frontend_emulator import StimTrain, ecg

list_devices()                       # ['PhysioD', 'Macro', 'Macro2+stim']
dev = open_device("Macro2+stim")     # substitute, not yet connected
dev.connect()
dev.status()                         # role='device_substitute', SIMULATED
dev.attach(0, lambda t: ecg(t, 60))  # synthetic source, volts
frames = dev.acquire(750, channels=[0, 1])   # SIMULATED µV, 24-bit quantised
dev.set_load(0, 5000); dev.set_compliance(30)
report = dev.deliver(StimTrain((0,), 10000, 100, 100, 1),
                     gate=gate, lock=lock, node="N1", token=tok)
# report: compliance-limited to 6000 µA, charge/phase, net charge,
# data_state SIMULATED, hardware_command_sent False — nothing was sent.
dev.disconnect()
```
Also: `set_gain`, `fail`/`heal` (lead-off rails + counted),
`set_exhaust`, `recovery_time_ms`. Acquire/deliver before `connect()`
raise `RuntimeError` — the substitute enforces the device lifecycle.
Macro and PhysioD substitutes refuse `deliver()` with
`HardwareLimitError`, exactly as record-only front ends would.

## Safety order (unchanged)
StimGate protocol limits + node-lock fencing token are checked before
the front end's hardware limits (1 µA–15 mA, ≥1 µs, ≤15 kHz,
compliance 9–30 V, pulse fits period). Protocol limits in tests are
placeholders, not recommendations. Assumptions (gain mapping,
single-pole 2 kHz, 10 kΩ load, artifact/exhaust taus) are parameters —
replace with measured values. MATLAB Mobile mirror: `matlab/`.

Attribution: Erik Ivan Rivera, DBA D3M13N 𖤐 CAPSULECRAFT. MIT License.
