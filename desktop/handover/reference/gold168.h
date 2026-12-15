#ifndef VTM_GOLD168_H
#define VTM_GOLD168_H
#include <stddef.h>
#include <stdint.h>
#ifdef __cplusplus
extern "C" {
#endif
/* Experimental raw-block reference only. Not masked or side-channel qualified.
 * rounds must be 12 (frozen control), 20 or 24; inverse must be 0 or 1.
 * Returns 1 on success, 0 on invalid input or SHAKE failure. Output is unchanged on failure.
 * Exactly 32 key bytes and 21 block bytes. In-place input/output supported.
 */
int gold168_block(unsigned rounds, int inverse, const uint8_t *key, size_t key_len,
                 const uint8_t *input, size_t input_len, uint8_t *output, size_t output_len);
#ifdef __cplusplus
}
#endif
#endif
