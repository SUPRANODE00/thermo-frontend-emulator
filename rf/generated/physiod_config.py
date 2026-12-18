"""AUTO-TAILORED by scripts/auto_tailor.py — do not hand-edit.
Device: PhysioD (emulator substitute, SIMULATED data, NOT real hardware).
Profile SHA-256: b0e06c103f62572ae2d4acf993d807e7cd5b83b01623918772f39764f3cc5808
RF config only: tx_enabled=False, region/channel/power UNSET placeholders.
external_actions_enabled=False. Does not validate clinical safety.
"""

PROFILE = {
  "adc_bits": 24,
  "band_high_hz": 2000,
  "band_low_hz": 0,
  "channels": 16,
  "cmrr_db": 110,
  "compliance_max_v": 0,
  "compliance_min_v": 0,
  "data_state": "SIMULATED",
  "default_gain": 24,
  "device": "PhysioD",
  "differential": true,
  "external_actions_enabled": false,
  "input_impedance_ohm": 1000000000,
  "is_real_hardware": false,
  "lsb_uv": 0.022,
  "rf_channel_plan": "UNSET",
  "rf_duty_cycle_max_pct": 1,
  "rf_link_mode": "CONFIG_ONLY_NO_TRANSMISSION",
  "rf_region": "UNSET",
  "rf_tx_enabled": false,
  "rf_tx_power_cap_dbm": "UNSET",
  "sample_rate_hz": 7500,
  "slug": "physiod",
  "stim_capable": false,
  "stim_max_freq_hz": 0,
  "stim_max_ma": 0,
  "stim_min_pw_us": 0,
  "stim_min_ua": 0
}

DEVICE = "PhysioD"
CHANNELS = 16
SAMPLE_RATE_HZ = 7500
STIM_CAPABLE = bool(0)
RF_TX_ENABLED = bool(0)
DATA_STATE = "SIMULATED"
EXTERNAL_ACTIONS_ENABLED = False
IS_REAL_HARDWARE = False
