/* AUTO-TAILORED by scripts/auto_tailor.py — do not hand-edit.
 * Device: Macro2+stim (emulator substitute, SIMULATED data, NOT real hardware)
 * Profile SHA-256: a7040a10685462cc253613c78ce6855a9ef7839b79c887250bf54081f2884c5c
 * RF: config only, transmission disabled. Region/channel/power are UNSET
 * placeholders to be supplied from measured/licensed values.
 * external_actions_enabled=false. Does not validate clinical safety. */
#ifndef THERMO_MACRO2_STIM_CONFIG_H
#define THERMO_MACRO2_STIM_CONFIG_H

#define THERMO_DEVICE_NAME          "Macro2+stim"
#define THERMO_CHANNELS             32
#define THERMO_DIFFERENTIAL         0
#define THERMO_SAMPLE_RATE_HZ       7500
#define THERMO_BAND_LOW_HZ          0
#define THERMO_BAND_HIGH_HZ         2000
#define THERMO_ADC_BITS             24
#define THERMO_DEFAULT_GAIN         24
#define THERMO_CMRR_DB              110
#define THERMO_INPUT_IMPEDANCE_OHM  1000000000LL

#define THERMO_STIM_CAPABLE         1
#define THERMO_STIM_MIN_UA          1
#define THERMO_STIM_MAX_MA          15
#define THERMO_STIM_MIN_PW_US       1
#define THERMO_STIM_MAX_FREQ_HZ     15000
#define THERMO_COMPLIANCE_MIN_V     9
#define THERMO_COMPLIANCE_MAX_V     30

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

#endif /* THERMO_MACRO2_STIM_CONFIG_H */
