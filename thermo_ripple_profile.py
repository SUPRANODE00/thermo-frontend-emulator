"""Minimal compatible StimGate profile module (device substitute, SIMULATED data).

Created because thermo_frontend_emulator.py imports it and no copy was supplied.
Protocol limits are caller-supplied placeholders, NOT recommendations and NOT
clinical safety validation. external_actions_enabled=false.
"""
from dataclasses import dataclass, field

external_actions_enabled = False

@dataclass
class StimRequest:
    amp_ua: float
    pw_us: float
    freq_hz: float
    duration_s: float

@dataclass
class StimLimits:
    max_amp_ua: float
    max_pw_us: float
    max_freq_hz: float
    max_charge_per_phase_nc: float
    max_duration_s: float

@dataclass
class RippleProfile:
    channels: int = 32
    front_ends: tuple = ()
    stim_limits: StimLimits = None
    _validated: bool = field(default=False, repr=False)
    _armed: bool = field(default=False, repr=False)

    def validate(self):
        if self.channels <= 0: raise ValueError("channels must be positive")
        if self.stim_limits is None: raise ValueError("stim_limits required")
        lim = self.stim_limits
        if min(lim.max_amp_ua, lim.max_pw_us, lim.max_freq_hz,
               lim.max_charge_per_phase_nc, lim.max_duration_s) <= 0:
            raise ValueError("all stim limits must be positive")
        self._validated = True
        return self

    def arm_stim(self):
        if not self._validated: raise ValueError("validate() before arm_stim()")
        self._armed = True
        return self

    def request(self, node, token, lock, req: StimRequest):
        """Return (ok, reasons). Checks node-lock fencing first, then protocol limits."""
        why = []
        if not self._armed: why.append("stim gate not armed")
        if lock is not None and not lock.verify(node, token):
            why.append("stale or invalid node-lock fencing token")
        lim = self.stim_limits
        if lim is not None:
            if req.amp_ua > lim.max_amp_ua: why.append(f"amp {req.amp_ua} uA exceeds protocol limit {lim.max_amp_ua} uA")
            if req.pw_us > lim.max_pw_us: why.append(f"pulse width {req.pw_us} us exceeds protocol limit {lim.max_pw_us} us")
            if req.freq_hz > lim.max_freq_hz: why.append(f"freq {req.freq_hz} Hz exceeds protocol limit {lim.max_freq_hz} Hz")
            charge_nc = req.amp_ua * req.pw_us / 1000.0
            if charge_nc > lim.max_charge_per_phase_nc:
                why.append(f"charge/phase {charge_nc} nC exceeds protocol limit {lim.max_charge_per_phase_nc} nC")
            if req.duration_s > lim.max_duration_s:
                why.append(f"duration {req.duration_s} s exceeds protocol limit {lim.max_duration_s} s")
        return (not why, why)
