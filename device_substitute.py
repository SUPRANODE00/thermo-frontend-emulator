"""Device-substitute interface layer — real-device emulator as a substitute.

Drop-in replacement API: application code talks to a device through
connect/status/acquire/deliver/disconnect. `open_device(name)` returns a
substitute front end (PhysioD, Macro, or Macro2+stim) behind that same
interface, so integration and closed-loop logic run unchanged where no
real front end is attached. Swapping in real hardware later means
replacing the object behind the interface, not rewriting call sites.

Boundaries, always: this is NOT real hardware, sends no hardware
commands, data_state is SIMULATED, external_actions_enabled=False, and
it does not validate clinical safety. Stimulation requests still pass
StimGate protocol limits + node-lock fencing before hardware limits.
"""
from thermo_frontend_emulator import PhysioD, Macro, StimTrain, FS, HardwareLimitError  # noqa: F401

_DEVICES = {
    "physiod": ("PhysioD", lambda **kw: PhysioD(**kw), False),
    "macro": ("Macro", lambda **kw: Macro(stim=False, **kw), False),
    "macro2+stim": ("Macro2+stim", lambda **kw: Macro(stim=True, **kw), True),
    "macro2stim": ("Macro2+stim", lambda **kw: Macro(stim=True, **kw), True),
}


def list_devices():
    """Names of front ends available as substitutes."""
    return ["PhysioD", "Macro", "Macro2+stim"]


class DeviceSubstitute:
    """A substituted front end behind the device interface.

    Wraps the emulator core; every result is SIMULATED data.
    """

    data_state = "SIMULATED"
    is_real_hardware = False
    external_actions_enabled = False

    def __init__(self, name="Macro2+stim", **kw):
        key = str(name).strip().lower()
        if key not in _DEVICES:
            raise ValueError(f"unknown device {name!r}; choose from {list_devices()}")
        self.name, factory, self.stim_capable = _DEVICES[key]
        self._fe = factory(**kw)
        self.connected = False

    # -- device lifecycle -------------------------------------------------
    def connect(self):
        self.connected = True
        return self.status()

    def disconnect(self):
        self.connected = False
        return self.status()

    def status(self):
        return {
            "device": self.name,
            "role": "device_substitute",
            "connected": self.connected,
            "is_real_hardware": False,
            "data_state": "SIMULATED",
            "external_actions_enabled": False,
            "hardware_command_sent": False,
            "channels": self._fe.n,
            "reference": self._fe.ref,
            "sample_rate_hz": FS,
            "gain": self._fe.gain,
            "range_v": self._fe.range_v,
            "lsb_uv": self._fe.lsb_uv,
            "stim_capable": self.stim_capable,
            "saturated_count": self._fe.saturated,
        }

    def _require_connected(self):
        if not self.connected:
            raise RuntimeError("device substitute not connected; call connect() first")

    # -- recording interface ----------------------------------------------
    def set_gain(self, gain):
        self._fe.set_gain(gain)

    def attach(self, ch, fn, source_ohms=0.0):
        """Attach a synthetic source (volts) to a channel."""
        self._fe.attach(ch, fn, source_ohms=source_ohms)

    def fail(self, ch):
        self._fe.fail(ch)  # lead-off: rails the channel, counted as saturation

    def heal(self, ch):
        self._fe.heal(ch)

    def acquire(self, n, channels=None):
        """n samples -> frames of SIMULATED micro-volts (24-bit quantised)."""
        self._require_connected()
        return self._fe.acquire(n, channels)

    # -- stimulation interface (Macro2+stim substitute only) --------------
    def set_compliance(self, volts):
        self._fe.set_compliance(volts)

    def set_exhaust(self, idx):
        self._fe.set_exhaust(idx)

    def set_load(self, ch, ohms):
        self._fe.set_load(ch, ohms)

    def deliver(self, train, gate=None, lock=None, node=None, token=None):
        """Validate + account a stim train. Nothing is sent to hardware.

        Order: StimGate protocol limits + node-lock fencing first (when a
        gate is supplied), then the front end's hardware limits. Returns
        the delivery report with SIMULATED labelling added.
        """
        self._require_connected()
        if not self.stim_capable:
            # Macro/PhysioD substitutes refuse exactly as the device would.
            raise HardwareLimitError(
                f"{self.name} substitute has no stimulation hardware")
        report = self._fe.deliver(train, gate, lock, node, token)
        report.update({
            "device": self.name,
            "role": "device_substitute",
            "data_state": "SIMULATED",
            "is_real_hardware": False,
            "hardware_command_sent": False,
            "external_actions_enabled": False,
        })
        return report

    def recovery_time_ms(self, ch, thr_uv=100.0, max_ms=300.0):
        self._require_connected()
        return self._fe.recovery_time_ms(ch, thr_uv=thr_uv, max_ms=max_ms)

    # Escape hatch for emulator-core access in tests/diagnostics.
    @property
    def core(self):
        return self._fe


def open_device(name="Macro2+stim", **kw):
    """Open a front end as a device substitute (not connected yet)."""
    return DeviceSubstitute(name, **kw)
