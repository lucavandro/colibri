#include <math.h>
#include <stdint.h>
#include <stdio.h>

#include "../st.h"

#define CHECK(condition) do { \
    if (!(condition)) { \
        fprintf(stderr, "%s:%d: check failed: %s\n", __FILE__, __LINE__, #condition); \
        return 1; \
    } \
} while (0)

static int test_loader_blocks(void) {
    const int n = ST_HALF_BLOCK_ELEMS + 13;
    float *out = malloc((size_t)n * sizeof(*out));
    CHECK(out != NULL);
    for (int dtype = 0; dtype < 3; dtype++) {
        FILE *f = tmpfile();
        CHECK(f != NULL);
        CHECK(fputc(0, f) != EOF);  /* nonzero tensor offset */
        for (int i = 0; i < n; i++) {
            uint16_t bits = (uint16_t)i;
            float value = (float)i;
            if (dtype == 2) CHECK(fwrite(&value, sizeof(value), 1, f) == 1);
            else CHECK(fwrite(&bits, sizeof(bits), 1, f) == 1);
        }
        CHECK(fflush(f) == 0);
        st_load_floats(fileno(f), dtype, 1, n, out, "test tensor");
        for (int i = 0; i < n; i++) {
            float expected = dtype == 2 ? (float)i :
                dtype == 0 ? bf16_to_f32((uint16_t)i) : f16_to_f32((uint16_t)i);
            CHECK(memcmp(out + i, &expected, sizeof(expected)) == 0);
        }
        CHECK(fclose(f) == 0);
    }
    free(out);
    return 0;
}

int main(void) {
    CHECK(test_loader_blocks() == 0);
    CHECK(bf16_to_f32(0x3f80) == 1.0f);
    CHECK(bf16_to_f32(0xc020) == -2.5f);
    CHECK(f16_to_f32(0x3c00) == 1.0f);
    CHECK(f16_to_f32(0xc100) == -2.5f);
    CHECK(f16_to_f32(0x0001) > 0.0f);
    CHECK(isinf(f16_to_f32(0x7c00)));
    CHECK(st_hash("tensor.weight") == st_hash("tensor.weight"));
    CHECK(st_hash("tensor.weight") != st_hash("tensor.bias"));

    puts("safetensors primitive tests: ok");
    return 0;
}
