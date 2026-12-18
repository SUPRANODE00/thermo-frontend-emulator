/* AUTO-TAILORED by scripts/auto_tailor.py — do not hand-edit.
 * Device: PhysioD (emulator substitute, SIMULATED data, NOT real hardware)
 * Profile SHA-256: b0e06c103f62572ae2d4acf993d807e7cd5b83b01623918772f39764f3cc5808
 * RF: config only, transmission disabled. Region/channel/power are UNSET
 * placeholders to be supplied from measured/licensed values.
 * external_actions_enabled=false. Does not validate clinical safety. */
#ifndef THERMO_PHYSIOD_CONFIG_H
#define THERMO_PHYSIOD_CONFIG_H

#define THERMO_DEVICE_NAME          "PhysioD"
#define THERMO_CHANNELS             16
#define THERMO_DIFFERENTIAL         1
#define THERMO_SAMPLE_RATE_HZ       7500
#define THERMO_BAND_LOW_HZ          0
#define THERMO_BAND_HIGH_HZ         2000
#define THERMO_ADC_BITS             24
#define THERMO_DEFAULT_GAIN         24
#define THERMO_CMRR_DB              110
#define THERMO_INPUT_IMPEDANCE_OHM  1000000000LL

#define THERMO_STIM_CAPABLE         0
#define THERMO_STIM_MIN_UA          0
#define THERMO_STIM_MAX_MA          0
#define THERMO_STIM_MIN_PW_US       0
#define THERMO_STIM_MAX_FREQ_HZ     0
#define THERMO_COMPLIANCE_MIN_V     0
#define THERMO_COMPLIANCE_MAX_V     0

/* RF link profile — placeholders, no transmission. */
#define THERMO_RF_REGION            "UNSET"
#define THERMO_RF_CHANNEL_PLAN      "UNSET"
#define THERMO_RF_TX_POWER_CAP_DBM  "UNSET"
#define THERMO_RF_DUTY_CYCLE_MAX_PCT 1
#define THERMO_RF_TX_ENABLED        0
#define THERMO_RF_LINK_MODE         "CONFIG_ONLY_NO_TRANSMISSION"

#define THERMO_DATA_STATE_SIMULATED 1
#define THERMO_EXTERNAL_ACTIONS_ENABLED 0
#define THERMO_IS_REAL_HARDWARE     0

#endif /* THERMO_PHYSIOD_CONFIG_H */
