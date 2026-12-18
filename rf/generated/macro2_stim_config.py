"""AUTO-TAILORED by scripts/auto_tailor.py — do not hand-edit.
Device: Macro2+stim (emulator substitute, SIMULATED data, NOT real hardware).
Profile SHA-256: a7040a10685462cc253613c78ce6855a9ef7839b79c887250bf54081f2884c5c
RF config only: tx_enabled=False, region/channel/power UNSET placeholders.
external_actions_enabled=False. Does not validate clinical safety.
"""

PROFILE = {
  "adc_bits": 24,
  "band_high_hz": 2000,
  "band_low_hz": 0,
  "channels": 32,
  "cmrr_db": 110,
  "compliance_max_v": 30,
  "compliance_min_v": 9,
  "data_state": "SIMULATED",
  "default_gain": 24,
  "device": "Macro2+stim",
  "differential": false,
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
  "slug": "macro2_stim",
  "stim_capable": true,
  "stim_max_freq_hz": 15000,
  "stim_max_ma": 15,
  "stim_min_pw_us": 1,
  "stim_min_ua": 1
}

DEVICE = "Macro2+stim"
CHANNELS = 32
SAMPLE_RATE_HZ = 7500
STIM_CAPABLE = bool(1)
RF_TX_ENABLED = bool(0)
DATA_STATE = "SIMULATED"
EXTERNAL_ACTIONS_ENABLED = False
IS_REAL_HARDWARE = False
