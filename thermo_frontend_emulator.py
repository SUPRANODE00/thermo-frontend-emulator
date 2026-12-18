"""
EXPLORER FRONT-END DEVICE EMULATORS (SUBSTITUTES): PhysioD, Macro, Macro2+stim
==========================================================
Run: python thermo_frontend_emulator.py --selftest | python thermo_frontend_emulator.py

From the spec pages
  PhysioD      16 ch true differential | 24-bit | 0.022 uV/bit | 7.5 kHz | DC-2 kHz
               CMRR 110 dB | noise <1 uVrms | range +/-0.1875 V (gain 24) .. +/-2 V (gain 1)
               input 1 GOhm || 20 pF
  Macro        32 ch single reference, same ADC/range figures, 1 GOhm || 20 pF
  Macro2+stim  adds stimulation: 1 uA..15 mA on any/all channels at once, compliance
               +/-9..30 V (configurable), min pulse width 1 us, up to 15 kHz,
               programmable waveforms/trains, "exhausting" (discharge to ground over one of
               5 selectable resistors), 1 GOhm || 150 pF

ASSUMPTIONS (the pages do not specify; all are constructor parameters)
  * PhysioD gain mapping assumed identical to Macro: gain 24 -> +/-0.1875 V, gain 1 -> +/-2 V.
  * Bandwidth modelled as a single-pole low pass at 2 kHz; noise (1 uVrms) added at the output.
  * Electrode load is resistive (default 10 kOhm). Stim artifact = I*Z decaying with
    decay_tau_ms (8 ms); exhaust settings use exhaust_taus_ms (5 placeholders). Replace with
    measured values for your electrodes/hardware.
  * Channels not passed to acquire() keep stale filter state (fine for emulation).

Real-device emulator substitute: drop-in replacement API (see device_substitute.py),
SIMULATED data, not real hardware, no hardware commands. Does not validate clinical safety. Protocol limits come from your
approved protocol via StimGate (thermo_ripple_profile.py), which sits in front of deliver().
"""
import math, random, sys
from dataclasses import dataclass

FS, BW = 7500, 2000
GAINS = {1: 2.0, 24: 0.1875}                 # gain -> +/- input range (V)


class HardwareLimitError(Exception): ...
class ConfigError(Exception): ...


# ---------- synthetic bio-signals (volts) ----------
def ecg(t, bpm=60, amp=1e-3):
    ph = t % (60.0 / bpm)
    return amp * math.exp(-0.5 * ((ph - 0.2) / 0.012) ** 2)


def resp(t, bpm=15, amp=2e-3):
    return amp * math.sin(2 * math.pi * bpm / 60 * t)


def make_emg(amp=5e-4, on=(0.5, 1.0), seed=0):
    r = random.Random(seed)
    return lambda t: r.gauss(0, amp) if on[0] <= t < on[1] else 0.0


# ---------- shared front end ----------
class FrontEnd:
    def __init__(self, n_ch, ref, gain=24, noise_uv=1.0, cmrr_db=110.0, seed=0):
        self.n, self.ref, self.cmrr_db, self.noise_uv = n_ch, ref, cmrr_db, noise_uv
        self.set_gain(gain)
        self.t, self.cm = 0.0, (lambda t: 0.0)
        self.src, self.ohms, self.dead = {}, {}, set()
        self.state, self.saturated = [0.0] * n_ch, 0
        self.alpha = 1 - math.exp(-2 * math.pi * BW / FS)
        self.rng = random.Random(seed)

    def set_gain(self, g):
        if g not in GAINS: raise ConfigError(f"gain must be one of {sorted(GAINS)}")
        self.gain = g

    @property
    def range_v(self): return GAINS[self.gain]

    @property
    def lsb_uv(self): return self.range_v / 2 ** 23 * 1e6

    def attach(self, ch, fn, source_ohms=0.0):
        if not 0 <= ch < self.n: raise KeyError(ch)
        self.src[ch], self.ohms[ch] = fn, source_ohms     # 1 GOhm input divides high-Z sources

    def fail(self, ch): self.dead.add(ch)                  # lead-off / dead electrode -> rails
    def heal(self, ch): self.dead.discard(ch)

    def _artifact(self, ch, t): return 0.0

    def acquire(self, n, channels=None):
        """n samples -> list of frames, each a list of micro-volts (24-bit quantised)."""
        chans, R, frames = list(channels or range(self.n)), self.range_v, []
        lsb = self.lsb_uv
        for _ in range(n):
            t, row = self.t, []
            for ch in chans:
                if ch in self.dead:
                    v = R; self.saturated += 1
                else:
                    v = self.src.get(ch, lambda _t: 0.0)(t) / (1 + self.ohms.get(ch, 0.0) / 1e9)
                    v += self.cm(t) * 10 ** (-self.cmrr_db / 20) + self._artifact(ch, t)
                if abs(v) > R: self.saturated += 1; v = math.copysign(R, v)
                self.state[ch] += self.alpha * (v - self.state[ch])
                y = self.state[ch] * 1e6 + self.rng.gauss(0, self.noise_uv)
                code = max(-(2 ** 23 - 1), min(2 ** 23 - 1, round(y / lsb)))
                row.append(code * lsb)
            frames.append(row); self.t += 1.0 / FS
        return frames


class PhysioD(FrontEnd):
    def __init__(self, **kw): super().__init__(16, "differential", **kw)


# ---------- Macro / Macro2+stim ----------
@dataclass
class StimTrain:
    channels: tuple
    amp_ua: float
    pw_us: float
    freq_hz: float
    n_pulses: int
    biphasic: bool = True
    interphase_us: float = 0.0


class Macro(FrontEnd):
    def __init__(self, stim=False, compliance_v=30.0, default_load_ohm=10_000.0,
                 decay_tau_ms=8.0, exhaust_taus_ms=(0.2, 0.5, 1.0, 2.0, 4.0), **kw):
        super().__init__(32, "single", **kw)
        self.stim, self.load, self.default_load = stim, {}, default_load_ohm
        self.decay_tau, self.exhaust_taus, self.exhaust = decay_tau_ms / 1e3, exhaust_taus_ms, None
        self.phases, self.stim_log = {}, []
        self.set_compliance(compliance_v)

    def set_compliance(self, v):
        if not 9.0 <= v <= 30.0: raise ConfigError("compliance must be 9..30 V")
        self.compliance_v = v

    def set_exhaust(self, idx):
        if idx is not None and not 0 <= idx < 5: raise ConfigError("5 selectable exhaust resistors (0..4)")
        self.exhaust = idx

    def set_load(self, ch, ohms): self.load[ch] = ohms

    def _validate(self, tr: StimTrain):
        if not self.stim: raise HardwareLimitError("this front end has no stimulation (Macro, not Macro2+stim)")
        if not tr.channels or any(not 0 <= c < 32 for c in tr.channels): raise HardwareLimitError("bad channels")
        if not 1 <= tr.amp_ua <= 15000: raise HardwareLimitError("current must be 1 uA..15 mA")
        if tr.pw_us < 1: raise HardwareLimitError("pulse width must be >= 1 us")
        if not 0 < tr.freq_hz <= 15000: raise HardwareLimitError("frequency must be <= 15 kHz")
        span = (2 if tr.biphasic else 1) * tr.pw_us + (tr.interphase_us if tr.biphasic else 0)
        if span > 1e6 / tr.freq_hz: raise HardwareLimitError("pulse does not fit in the period")

    def deliver(self, tr: StimTrain, gate=None, lock=None, node=None, token=None):
        from thermo_ripple_profile import StimRequest
        self._validate(tr)
        if gate is not None:                                  # protocol limits + node-lock fencing
            ok, why = gate.request(node, token, lock,
                                   StimRequest(tr.amp_ua, tr.pw_us, tr.freq_hz, tr.n_pulses / tr.freq_hz))
            if not ok: raise PermissionError(", ".join(why))
        tau = self.decay_tau if self.exhaust is None else self.exhaust_taus[self.exhaust] / 1e3
        rep = {"channels": {}, "duration_s": tr.n_pulses / tr.freq_hz}
        for ch in tr.channels:
            z = self.load.get(ch, self.default_load)
            i_ua = min(tr.amp_ua, self.compliance_v / z * 1e6)
            rep["channels"][ch] = {"delivered_ua": i_ua, "compliance_hit": i_ua < tr.amp_ua,
                                   "charge_per_phase_nc": i_ua * tr.pw_us / 1000.0,
                                   "net_charge_nc": 0.0 if tr.biphasic else i_ua * tr.pw_us / 1000.0}
            v = i_ua * 1e-6 * z
            for k in range(tr.n_pulses):
                t0 = self.t + k / tr.freq_hz
                self.phases.setdefault(ch, []).append((t0, tr.pw_us / 1e6, v, tau))
                if tr.biphasic:
                    self.phases[ch].append((t0 + (tr.pw_us + tr.interphase_us) / 1e6, tr.pw_us / 1e6, -v, tau))
        self.stim_log.append((self.t, tr)); return rep

    def _artifact(self, ch, t):
        ph, tot = self.phases.get(ch), 0.0
        if not ph: return 0.0
        for e in list(ph):
            t0, d, v, tau = e
            if t < t0: continue
            if t < t0 + d: tot += v
            elif t - t0 - d > 12 * tau: ph.remove(e)
            else: tot += v * math.exp(-(t - t0 - d) / tau)
        return tot

    def recovery_time_ms(self, ch, thr_uv=100.0, max_ms=300.0):
        """Time after a delivery until the recorded channel stays within +/-thr_uv."""
        t_start, quiet = self.t, 0
        while (self.t - t_start) * 1e3 < max_ms:
            quiet = quiet + 1 if abs(self.acquire(1, [ch])[0][0]) < thr_uv else 0
            if quiet >= 5: return (self.t - t_start) * 1e3
        return None


def run_closed_loop(fe, intents, trains, gate, lock, node, token):
    """Map thermo intents to stim trains; gate and node-lock decide what actually fires."""
    out = {"delivered": 0, "blocked": 0, "no_action": 0}
    for it in intents:
        if it not in trains: out["no_action"] += 1; continue
        try: fe.deliver(trains[it], gate, lock, node, token); out["delivered"] += 1
        except PermissionError: out["blocked"] += 1
    return out


# ---------- self-test ----------
def _rms(frames, i=0): return math.sqrt(sum(f[i] ** 2 for f in frames) / len(frames))


def selftest():
    # PhysioD spec figures
    p = PhysioD(noise_uv=0.0)
    assert p.n == 16 and abs(p.lsb_uv - 0.022) < 0.001 and p.range_v == 0.1875
    p.set_gain(1); assert p.range_v == 2.0; p.set_gain(24)
    p.attach(0, lambda t: 100e-6)                              # quantisation / DC response
    assert abs(p.acquire(300, [0])[-1][0] - 100.0) < 0.05
    p.cm = lambda t: 1.0                                       # 1 V common mode -> ~3.16 uV at 110 dB
    assert abs(p.acquire(300, [1])[-1][0] - 3.162) < 0.05
    p.cm = lambda t: 0.0
    p.attach(2, lambda t: 100e-6, source_ohms=1e7)             # 10 MOhm source vs 1 GOhm input
    assert abs(p.acquire(300, [2])[-1][0] - 99.01) < 0.05
    for f, lo, hi in ((100, 0.97, 1.02), (2000, 0.6, 0.9)):    # DC-2 kHz bandwidth
        q = PhysioD(noise_uv=0.0)
        q.attach(0, lambda t, f=f: 0.05 * math.sin(2 * math.pi * f * t))
        fr = q.acquire(3000, [0])[1500:]
        r = _rms(fr) * math.sqrt(2) / 50000
        assert lo < r < hi, (f, r)
    d = PhysioD(noise_uv=0.0); d.fail(3)                       # lead-off rails the channel
    assert d.acquire(50, [3])[-1][0] > 187000 and d.saturated > 0
    n = PhysioD(noise_uv=1.0, seed=2); fr = [x[0] for x in n.acquire(4000, [0])]
    mu = sum(fr) / len(fr); sd = math.sqrt(sum((x - mu) ** 2 for x in fr) / len(fr))
    assert 0.85 < sd < 1.15, sd                                # ~1 uVrms
    e = PhysioD(noise_uv=1.0, seed=1); e.attach(0, lambda t: ecg(t, 60))
    s = [x[0] for x in e.acquire(5 * FS, [0])]                 # 5 s of 60 bpm ECG -> 5 beats
    beats = sum(1 for a, b in zip(s, s[1:]) if a < 500 <= b)
    assert beats == 5, beats

    # Macro (record only)
    m = Macro()
    assert m.n == 32 and m.ref == "single"
    try: m.deliver(StimTrain((0,), 100, 100, 100, 1)); assert False
    except HardwareLimitError: pass
    # Macro2+stim hardware limits
    s2 = Macro(stim=True)
    for bad in (StimTrain((0,), 0.5, 100, 100, 1), StimTrain((0,), 15001, 100, 100, 1),
                StimTrain((0,), 100, 0.5, 100, 1), StimTrain((0,), 100, 100, 15001, 1),
                StimTrain((0,), 100, 40, 15000, 1), StimTrain((32,), 100, 100, 100, 1)):
        try: s2.deliver(bad); assert False, bad
        except HardwareLimitError: pass
    for v in (8, 31):
        try: s2.set_compliance(v); assert False
        except ConfigError: pass
    # compliance limiting, charge, 32 simultaneous channels
    s2.set_compliance(30); s2.set_load(0, 5000)
    r = s2.deliver(StimTrain((0,), 10000, 100, 100, 1))["channels"][0]
    assert r["compliance_hit"] and abs(r["delivered_ua"] - 6000) < 1e-6
    r = s2.deliver(StimTrain((1,), 1000, 200, 100, 1))["channels"][1]
    assert not r["compliance_hit"] and r["charge_per_phase_nc"] == 200 and r["net_charge_nc"] == 0
    assert len(s2.deliver(StimTrain(tuple(range(32)), 500, 100, 100, 1))["channels"]) == 32
    # exhausting shortens post-stim recovery
    times = []
    for ex in (None, 0):
        mm = Macro(stim=True, noise_uv=1.0); mm.set_gain(1); mm.set_exhaust(ex)
        mm.deliver(StimTrain((0,), 1000, 200, 100, 1)); times.append(mm.recovery_time_ms(0))
    assert times[1] < times[0] / 3, times
    # protocol gate + node lock in front of the hardware
    from thermo_ripple_profile import RippleProfile, StimLimits
    from thermo_intent_training import NodeLock
    gate = RippleProfile(channels=32, front_ends=("Macro2+stim",),
                         stim_limits=StimLimits(2000, 500, 200, 500, 10)).validate().arm_stim()  # EXAMPLE limits
    lock = NodeLock(); tok = lock.acquire("N1", "w1"); fe = Macro(stim=True)
    ok_t, hi_t = StimTrain((0,), 1000, 200, 100, 3), StimTrain((0,), 3000, 200, 100, 3)
    fe.deliver(ok_t, gate, lock, "N1", tok)
    for tr, tk in ((hi_t, tok), (ok_t, tok + 1)):
        try: fe.deliver(tr, gate, lock, "N1", tk); assert False
        except PermissionError: pass
    res = run_closed_loop(fe, ["HOLD", "COOL", "HEAT", "COOL"], {"COOL": ok_t, "HEAT": ok_t},
                          gate, lock, "N1", tok)
    assert res == {"delivered": 3, "blocked": 0, "no_action": 1}, res
    print("FRONT-END DEVICE-SUBSTITUTE EMULATOR CHECKS PASSED", {"recovery_ms": [round(x, 1) for x in times], "loop": res})


if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    else:
        fe = Macro(stim=True); fe.set_gain(1)
        print(fe.deliver(StimTrain((0,), 1000, 200, 100, 1))["channels"][0])
        print("recovery ms:", fe.recovery_time_ms(0))
