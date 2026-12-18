/* RF link embedded stub — COMPLETED, config-only.
 * Frames and checksums telemetry packets in memory. There is no radio
 * driver, no transmission path, and rf_link_transmit() always returns
 * RF_LINK_DISABLED while THERMO_RF_TX_ENABLED is 0 (auto-tailored).
 * Emulator substitute, SIMULATED data, not real hardware.
 * external_actions_enabled=false. */
#ifndef THERMO_RF_LINK_STUB_H
#define THERMO_RF_LINK_STUB_H

#include <stddef.h>
#include <stdint.h>

#define RF_LINK_OK        0
#define RF_LINK_DISABLED (-1)  /* tx_enabled=false: nothing is ever sent */
#define RF_LINK_BAD_ARG  (-2)
#define RF_LINK_TOO_BIG  (-3)

#define RF_FRAME_MAGIC   0xD3u
#define RF_FRAME_MAX_PAYLOAD 240u
#define RF_FRAME_OVERHEAD    6u  /* magic, device_id, seq16, len, crc8 */

/* CRC-8 (poly 0x07) over a buffer. Pure function, no I/O. */
uint8_t rf_crc8(const uint8_t *data, size_t len);

/* Build a framed packet into out[]: [magic][device_id][seq lo][seq hi]
 * [len][payload...][crc8]. Returns total frame length, or a negative
 * RF_LINK_* code. Builds in memory only — sends nothing. */
int rf_frame_build(uint8_t device_id, uint16_t seq,
                   const uint8_t *payload, size_t payload_len,
                   uint8_t *out, size_t out_cap);

/* Verify a framed packet's magic, length, and CRC. RF_LINK_OK if valid. */
int rf_frame_verify(const uint8_t *frame, size_t frame_len);

/* Transmission entry point. Always RF_LINK_DISABLED in this substitute:
 * the tailored config hard-codes tx_enabled=false and no radio driver is
 * linked. A real build replaces this file behind the same signature. */
int rf_link_transmit(const uint8_t *frame, size_t frame_len);

#endif /* THERMO_RF_LINK_STUB_H */
