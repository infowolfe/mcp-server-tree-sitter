@interface Root
@end

typedef int Count;
typedef int (*Handler)(int name);
typedef int Tone;

struct Pair {
    int name;
    int other;
    unsigned on : 1;
    int : 3;
};

struct __attribute__((packed)) Packed {
    char raw;
};

union Slot {
    int name;
    char raw;
};

enum Color : int {
    Red = 1,
    Blue
};

enum : Tone {
    Low,
    High = 2
};

static int cached;
extern int shared;
volatile int signal_value;
const int fixed = 1;
_Alignas(8) int aligned;
unsigned long wide;
long long wider;
signed short small;
_Complex double real_part;
_Atomic int atomic_flag;
int * _Nullable maybe;
int * __restrict__ restricted;

int slot = 1;
int xs[4] = {[0] = 1, [1 ... 3] = 2};
struct Pair origin = {.name = 1, .other = 2};
struct Pair copied = (struct Pair){.name = 1};

int *pointer;
int (*function_pointer)(int name);
int apply(int (*)(int name));
int log_line(int name, ...) {
    return name;
}

static inline int identity(int name) {
    return name;
}

__attribute__((unused)) int marked;
int plain(int name) __attribute__((unused));
