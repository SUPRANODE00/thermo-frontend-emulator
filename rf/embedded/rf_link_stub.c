/* RF link embedded stub — completed implementation, config-only.
 * See rf_link_stub.h. No radio, no transmission, SIMULATED data. */
#include "rf_link_stub.h"

uint8_t rf_crc8(const uint8_t *data, size_t len) {
    uint8_t crc = 0;
    if (data == NULL) return 0;
    for (size_t i = 0; i < len; i++) {
        crc ^= data[i];
        for (int bit = 0; bit < 8; bit++)
            crc = (crc & 0x80u) ? (uint8_t)((crc << 1) ^ 0x07u)
                                : (uint8_t)(crc << 1);
    }
    return crc;
}

int rf_frame_build(uint8_t device_id, uint16_t seq,
                   const uint8_t *payload, size_t payload_len,
                   uint8_t *out, size_t out_cap) {
    if (out == NULL || (payload == NULL && payload_len > 0))
        return RF_LINK_BAD_ARG;
    if (payload_len > RF_FRAME_MAX_PAYLOAD) return RF_LINK_TOO_BIG;
    size_t total = RF_FRAME_OVERHEAD + payload_len;
    if (out_cap < total) return RF_LINK_TOO_BIG;
    out[0] = RF_FRAME_MAGIC;
    out[1] = device_id;
    out[2] = (uint8_t)(seq & 0xFFu);
    out[3] = (uint8_t)((seq >> 8) & 0xFFu);
    out[4] = (uint8_t)payload_len;
    for (size_t i = 0; i < payload_len; i++) out[5 + i] = payload[i];
    out[5 + payload_len] = rf_crc8(out, 5 + payload_len);
    return (int)total;
}

int rf_frame_verify(const uint8_t *frame, size_t frame_len) {
    if (frame == NULL || frame_len < RF_FRAME_OVERHEAD) return RF_LINK_BAD_ARG;
    if (frame[0] != RF_FRAME_MAGIC) return RF_LINK_BAD_ARG;
    if ((size_t)frame[4] + RF_FRAME_OVERHEAD != frame_len) return RF_LINK_BAD_ARG;
    return rf_crc8(frame, frame_len - 1) == frame[frame_len - 1]
               ? RF_LINK_OK : RF_LINK_BAD_ARG;
}

int rf_link_transmit(const uint8_t *frame, size_t frame_len) {
    (void)frame; (void)frame_len;
    /* tx_enabled=false in every auto-tailored config; no driver linked. */
    return RF_LINK_DISABLED;
}
