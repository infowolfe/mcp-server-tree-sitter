#include <stddef.h>
#include <uchar.h>
#include <wchar.h>

/* Declarations, statements, and expressions. */

enum Color : int {
    COLOR_RED = 1,
    COLOR_BLUE,
    COLOR_GREEN = 4,
};

struct Pair {
    int left;
    int right;
    unsigned flags : 3;
    int tagged [[maybe_unused]];
};

union Number {
    int as_int;
    float as_float;
};

typedef int alias_t;
typedef int *ptr_t;

[[gnu::unused]] int prefixed;
int marked [[maybe_unused]];
alignas(8) int aligned_value;
constexpr int limit = 8;
thread_local int thread_value;
static int cached;
const int constant = 1;
volatile int volatile_value;
_Atomic int atomic_value;
extern int external[];
int buffer[8];
unsigned long long wide_value;
int (*callbacks[4])(int name);
void prototype(int data[static const 4], int count, int dynamic[count]);
_Noreturn void stop(int code);
int format(const char *text, ...);

typeof(int) type_of_int;
void *null_pointer = nullptr;
bool enabled = true;
bool disabled = false;

struct Pair points[] = {
    [0] = {.left = 1, .right = 2},
};

#ifdef LINKAGE_C
extern "C" {
    int foreign_value;
    int foreign_add(int left, int right);
}
#endif

static inline int add(int left, int right) {
    return left + right;
}

int control(int value) {
    auto int automatic = 1;
    register int fast = 2;
    int index = 0;
    int total = automatic + fast;
    int values[4] = {1, 2, 3, 4};
    struct Pair pair = {.left = value, .right = 1};
    int *items = (int[]){value, 1};
    alias_t alias = value;
    ptr_t pointer = &value;
    int *restrict restricted = pointer;
    char letter = 'A';
    char escaped = '\n';
    wchar_t wide_letter = L'A';
    char8_t utf_letter = u8'\x41';
    const char *message = "hello\n";
    const char *joined = "hello" "world";
    const wchar_t *wide_text = L"wide";
    const char8_t *utf_text = u8"utf";
    int decimal = 42;
    int hex = 0x2Au;
    int binary = 0b101010;
    int separated = 1'000;
    double scaled = 1.5e-2;
    // line comment beside a declaration
    int mixed = (value + 1) * (value - 1);

    if (value) {
        total = value;
    } else {
        total = 1;
    }

    while (index < value) {
        index++;
    }

    do {
        index--;
    } while (index);

    for (int step = 0; step < value; step++) {
        if (!step) {
            continue;
        }
        break;
    }

    switch (value) {
    case 1:
        [[fallthrough]];
    default:
        total += value;
        break;
    }

    if (!total) {
        goto done;
    }

    total = add(total, (int)scaled);
    total = total ? total : 1;
    total += sizeof value;
    total += sizeof(int *);
    total += sizeof(int (*)[4]);
    total += sizeof(int *(*)(void));
    total += sizeof(int (*));
    total += alignof(struct Pair);
    total += offsetof(struct Pair, right);
    total += _Generic(value, int: 1, default: 0);
    total += ++index;
    total += index++;
    total += values[0];
    total += pair.left;
    total += (&pair)->right;
    total += !value + ~value + -value + +value;
    total += *pointer;
    total &= value;
    total -= 1;
    {
        int left = 1;
        int right = 2;
        for (left = 1, right = 2; left < 2; left++, right++) {
            total += left;
        }
        total += left == right || left != right || left <= right;
        total += (left << 1) >> 1;
        total += (left && right) || ((left & right) | (left ^ right));
    }
    (void)alias;
    (void)items;
    (void)letter;
    (void)escaped;
    (void)wide_letter;
    (void)utf_letter;
    (void)message;
    (void)joined;
    (void)wide_text;
    (void)utf_text;
    (void)decimal;
    (void)hex;
    (void)binary;
    (void)separated;
    (void)restricted;
    (void)mixed;
    (void)limit;
    (void)constant;

done:
    return total;
}
