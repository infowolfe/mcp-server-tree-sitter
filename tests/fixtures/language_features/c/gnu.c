/* GNU C extensions that the grammar models as their own nodes. */

struct __attribute__((packed)) Packed {
    char first;
    int second;
};

enum Flag {
    FLAG_NONE = 0,
    FLAG_SET = 1,
} __attribute__((packed));

__attribute__((unused)) int unused_value;

int extended_value = __extension__ 1;

int renamed __asm__("renamed_symbol");

int spans[] = {
    [0] = 1,
    [1 ... 3] = 2,
};

int asm_mix(int right) {
    int left = 0;
    __asm__ volatile inline (
        "nop"
        : [out] "=r" (left)
        : [in] "r" (right)
        : "eax", "memory"
    );
    __asm__ goto (
        "nop"
        :
        :
        :
        : done
    );
done:
    return left;
}
