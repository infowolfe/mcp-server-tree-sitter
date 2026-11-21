// Reflection and expansion syntax from the C++26 grammar.
constexpr auto type_info = ^^int;
constexpr auto global_info = ^^::;

namespace spliced = [:type_info:];
using Spliced = [:type_info:];

[[=1]] void annotated();
[[=2, =3]] void annotated_pair();

struct AnnotatedRow {
    [[=Option{true}]] int enabled;
};

consteval {
    int folded = 1;
}

void reflect(int info) {
    int value = [:info:];
    int specialized = template [:info:]<1>;
    auto made = typename [:info:](1);
    auto listed = typename [:info:]{1};
    template for (int item : {1, 2}) {
        (void)item;
    }
    template for (constexpr int index : {1, 2}) {
        (void)index;
    }
}
