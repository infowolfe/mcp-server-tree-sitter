#define true 1
#define false 0
#define nullptr ((void *)0)
#define NULL nullptr
#define offsetof(type, member) __builtin_offsetof(type, member)

struct Pair {
    int name;
    int other;
};

static int identity(int name) {
    return name;
}

@interface Root
@end

@implementation Root
- (int)greet:(int)name {
    int copy = name;
    int *pointer = &copy;
    int value = *pointer;
    value++;
    ++value;
    value += 1;
    value %= 2;
    int arithmetic = value + name - 1 * 2 / 1;
    int bits = (value << 1) | (value & 1) ^ (value >> 1);
    int logic = value && name || !value || value != 0;
    int picked = value == name ? value : 0;
    int grouped = (value, name);
    int casted = (int)value;
    int sized = sizeof value + sizeof(int) + sizeof(int[4]);
    int aligned = _Alignof(int);
    int extended = __extension__ value;
    int generic = _Generic(value, int: 1, default: 0);
    typeof(name) typed = name;
    char letter = 'a';
    char escaped = '\n';
    const char *text = "ab" "cd";
    const char *utf = u8"utf";
    int flag = true && false;
    int *nothing = nullptr;
    int *null_pointer = NULL;
    int called = identity(value);
    int from_macro = offsetof(struct Pair, name);
    struct Pair pair = (struct Pair){.name = value};
    int field = pair.name;
    struct Pair *row = &pair;
    int arrow = row->name;
    int cells[2] = {1, 2};
    int indexed = cells[0];
    int inner = ({
        int nested = value;
        nested;
    });
    int out = 0;
    __asm__ __volatile__ goto(
        "nop"
        : [out] "=r"(out)
        : [in] "r"(name)
        : "memory"
        : done);
done:
    return called + from_macro + field + arrow + indexed + inner + out + arithmetic +
        bits + logic + picked + grouped + casted + sized + aligned + extended + generic +
        typed + letter + escaped + flag + (nothing == null_pointer);
}
@end
