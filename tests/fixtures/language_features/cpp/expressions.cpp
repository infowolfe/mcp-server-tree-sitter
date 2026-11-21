#include <compare>
#include <new>
#include <stddef.h>

#define PREFIX "pre"

int operator""_km(unsigned long long) { return 0; }
int operator""_sv(const char *, size_t) { return 0; }
int operator""_ch(char) { return 0; }

const char *greeting = "hello\n";
const char *raw = R"end(hello)end";
const char *raw_plain = R"(hello)";
const char *joined = "left" "right";
const char *prefixed = PREFIX "suffix";
const char8_t *utf = u8"utf";
const wchar_t *wide = L"wide";
char letter = 'a';
char escaped = '\n';
char wide_letter = L'a';
int decimal = 1'000;
int hex = 0xFF;
int binary = 0b1010;
double real = 1.5e-2;
auto distance = 42_km;
auto text = "hi"_sv;
auto tagged = 'a'_ch;
auto raw_tagged = R"d(raw)d"_sv;
bool yes = true;
bool no = false;
int *null_pointer = nullptr;

struct Point {
    int x;
    int y;
};

struct Indexer {
    int operator[](int, int) { return 0; }
};

int identity(int value);

void take(Point value);

int exercise(int left, int right, int *pointer, Point *point) {
    int value = left + right - left * right / 1 % 2;
    value = left << 1 >> 1;
    value = left and right;
    value = left or right;
    value = left bitand right;
    value = left bitor right;
    value = left xor right;
    value = left not_eq right;
    value = left == right;
    value = left < right;
    value = not left;
    value = compl left;
    value = !left;
    value = ~left;
    value = -left;
    value = +left;
    left += right;
    left -= right;
    left *= right;
    left /= 1;
    left %= 2;
    left <<= 1;
    left >>= 1;
    left &= right;
    left |= right;
    left ^= right;
    left and_eq right;
    left or_eq right;
    left xor_eq right;
    left = right;
    auto ordered = left <=> right;
    int picked = left ? right : 0;
    int comma = (++left, right);
    int casted = (int)left;
    int functional = int(left);
    int sized = sizeof(int);
    int sized_expr = sizeof left;
    int aligned = alignof(int);
    int offset = offsetof(Point, x);
    int bumped = ++left + right--;
    int pointed = *pointer;
    int *address = &left;
    int indexed = Indexer{}[left += 1, right];
    int called = identity(left);
    int templated = identity<int>(left);
    int converted = static_cast<int>(left);
    Point made = (Point){1, 2};
    Point braced = Point{1, 2};
    Point designated = Point{.x = left, .y = right};
    take(braced);
    int *placed = ::new (pointer) int(left);
    int *array = new int[right];
    delete placed;
    ::delete[] array;
    (void)value;
    (void)ordered;
    (void)picked;
    (void)comma;
    (void)casted;
    (void)functional;
    (void)sized;
    (void)sized_expr;
    (void)aligned;
    (void)offset;
    (void)bumped;
    (void)pointed;
    (void)address;
    (void)indexed;
    (void)called;
    (void)templated;
    (void)converted;
    (void)made;
    (void)designated;
    (void)point;
    return left;
}

int identity(int value) { return value; }

int sparse() {
    int values[4] = {[0] = 1, [1 ... 3] = 2};
    return values[0];
}
