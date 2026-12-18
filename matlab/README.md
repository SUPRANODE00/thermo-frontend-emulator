# MATLAB Mobile layer — device-substitute detection & synchronization (SIMULATED data)

**Device-substitute layer, SIMULATED data — no real hardware, no network calls, does NOT validate clinical safety · `external_actions_enabled=false`**

Mirrors the Python device-substitute topology (drop-in replacement interface) for use from a phone/tablet: substitute
service discovery (SIMULATED data), 7.5 kHz macro / 30 kHz micro timestamp synchronization, and
the closed-loop stimulation gate as a fail-closed placeholder.

## Files
- `thermo_detect_services.m` — substitute discovery of PhysioD, Macro,
  Macro2+stim, Micro2, AnalogDigitalIO, and Summit (name, kind, channels,
  sample rate, stim capability, `SIMULATED` data state). Nothing is probed.
- `thermo_sync_timestamps.m` — common-clock map: macro contacts at
  7.5 kS/s, microwires and Analog + Digital I/O at 30 kS/s (exact 4:1, every
  macro sample coincides with every 4th micro sample). `offset_us` is a
  placeholder — replace with a measured alignment offset on a real rig.
- `thermo_closed_loop_gate.m` — gate placeholder mirroring the Python
  `StimGate` order: node-lock fencing token, then protocol limits
  (placeholders, not recommendations). Even an allowed request returns a
  substitute decision only (SIMULATED data); `hardware_command_sent` is always `false`.
  Called with no arguments it denies — fail closed by design.
- `thermo_matlab_mobile_demo.m` — run-all demo with a synthetic trace plot.

## MATLAB Mobile steps
1. Install **MATLAB Mobile** (MathWorks) and sign in with your own MathWorks
   account — never share credentials in chat or in this repo.
2. Upload this `matlab/` folder to **MATLAB Drive** (drive.mathworks.com or
   the app's Files tab), keeping the four `.m` files together.
3. In MATLAB Mobile, open `thermo_matlab_mobile_demo.m` and tap **Run**.
   No toolboxes, sensors, or device connections are required.
4. Check the output: 6 substitute services (SIMULATED data), 7500 macro + 30000 micro samples
   for 1 s, gate DENIED by default then SIMULATED-ALLOW with a matched token.
5. Desktop MATLAB works identically: add `matlab/` to the path and run the demo.

## Boundaries
Detection is a fixed substitute registry, not a bus scan; synchronization is
arithmetic on nominal rates, not a measured clock; the gate cannot deliver
stimulation. Real Ripple hardware is controlled only through Ripple's own
software and approvals — this substitute layer must not be wired to it as-is; it replaces the device in software only.

- `thermo_field_services.m` — Essentials Global Field Services snapshot (SIMULATED replicated endpoint retainment, service potentials).
