// Copyright (c) 2026 Peasant Smith and the Project Maya contributors (MIT; https://github.com/mw00/project-maya, v1.1.17).
// Ported into Strata (third_party/project-maya/NOTICE.md, LICENSE); changes are in the git history of this file.
// src/ds4/ds4_q5k.cuh - one value of a ggml Q5_K superblock (256 values, 176 bytes: d, dmin F16, scales[12] a 6-bit
// scale + 6-bit min per 32-value sub-block, qh[32] the 5th bit of each of the 256 codes, qs[128] their low 4 bits), as
// ggml's dequantize_row_q5_K computes it: d * sc * (low | 16*hbit) - dmin * m, the products in that order in F32 - the
// same bits (the Engram tables a GGUF may hold in Q5_K, and the same value ds4_iq.cu's decode_b<kQ5_K> decodes).
#pragma once

#include <cuda_fp16.h>
#include <cstdint>

namespace strata::ds4 {

constexpr int kQ5kBytes = 176;

__device__ __forceinline__ float q5k_value(const uint8_t* __restrict__ b, int i) {
    const int sub = i >> 5, pos = i & 31;   // (ggml's loop: the 32-value sub-block, its position in it)
    const uint8_t* sc = b + 4;              // (ggml's get_scale_min_k4: a 6-bit scale and 6-bit min a sub-block)
    int s, m;
    if (sub < 4) {
        s = sc[sub] & 63;
        m = sc[sub + 4] & 63;
    } else {
        s = (sc[sub + 4] & 0xF) | ((sc[sub - 4] >> 6) << 4);
        m = (sc[sub + 4] >> 4) | ((sc[sub] >> 6) << 4);
    }
    const uint8_t nb = b[48 + 32 * (sub >> 1) + pos];   // (the two sub-blocks a pair share its 32 bytes: low/high nibble)
    const int lo = (sub & 1) ? (nb >> 4) : (nb & 15);
    const int q = lo | (((b[16 + pos] >> sub) & 1) << 4);   // (the 5th bit, from qh)
    const float d = __half2float(__ushort_as_half((unsigned short) (b[0] | (b[1] << 8))));
    const float dmin = __half2float(__ushort_as_half((unsigned short) (b[2] | (b[3] << 8))));
    return __fsub_rn(__fmul_rn(__fmul_rn(d, (float) s), (float) q), __fmul_rn(dmin, (float) m));
}

}  // namespace strata::ds4
