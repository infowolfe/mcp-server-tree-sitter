typedef const int *ConstPtr;
typedef int Func(int value);
typedef int Array[4];
typedef unsigned long long Big;

using Int = int;
using FuncAlias = int(int);

enum class Color : int { Red = 1, Green, Blue = Red };
enum Plain { One = 1, Two };
using enum Color;

struct Flags {
    int flag : 3;
    mutable int cache;
};

union Bits {
    int word;
    char bytes[4];
};

struct Ally;

struct Abstract {
    virtual ~Abstract() = 0;
};

Abstract::~Abstract() {}

struct Left {
    virtual int left() const { return 1; }
};

struct Right {};

struct Child final : public Left, virtual protected Right {
    int left() const override final { return 2; }
};

class Host {
public:
    int member;
    int brace{0};

    explicit Host(int value);
    explicit(true) Host(double value);
    Host(const Host &) = delete;
    Host(Host &&) = default;
    virtual ~Host();
    void gone() = delete;

    void touch(this Host &self);
    void lvalue_only() &;
    void rvalue_only() &&;
    int operator[](int index);
    int operator()(int value);
    int operator+(int value) const;
    bool operator==(const Host &) const = default;
    operator int() const;
    int operator co_await();
    Host *operator->() { return this; }

    template <typename T>
    int method(T value) {
        return static_cast<int>(sizeof(value));
    }

    int read() const { return this->member; }
    int qualified() const { return this->Host::member; }

    friend struct Ally;
    friend int helper(int value);
    constexpr friend int secret() { return 1; }

protected:
    int mid;
private:
    int hidden;
};

Host::Host(int value) : member(value), brace{value} {}
Host::~Host() {}
void Host::touch(this Host &self) { self.member = 1; }
void Host::lvalue_only() & {}
void Host::rvalue_only() && {}
int Host::operator[](int index) { return index + member; }
int Host::operator()(int value) { return value; }
int Host::operator+(int value) const { return member + value; }
Host::operator int() const { return member; }

struct Box {
    int member;
    Box() try : member(1) {
    } catch (const int &) {
    } catch (...) {
    }
};

template <typename T>
struct DerivedFrom : T::template Base<int> {
    int member;
    DerivedFrom(int value) : T::template Base<int>(), member(value) {}
};

template <typename T, int Size, template <typename> class Container, typename... Pack>
struct TemplateHost {
    T value;
    Container<T> nested;
};

template <typename T = int, int Size = 4>
struct Defaulted {};

template <template <typename> class Container>
struct Wrapped {};

template <typename... Pack>
struct PackBox {};

template <typename T>
T identity(T value) {
    return value;
}

extern template int identity<int>(int);
template int identity<int>(int);

template <typename... Pack>
void spread(Pack... values) {
    (void)sizeof...(values);
    consume(values...);
    (values + ...);
    (... + values);
    (values + ... + 0);
    PackBox<Pack...> box;
    auto captured = [values...] { return 0; };
    (void)box;
    (void)captured;
}

template <typename... Pack>
void spread_ref(Pack &&...values) {}

template <typename T>
void dependent(T object) {
    typename T::value_type nested = object;
    using Inner = typename T::value_type;
    object.template method<int>(1);
    (void)nested;
}

template <typename T>
concept True = true;

template <typename T>
concept Addable = requires(T value) {
    value + value;
    typename T::inner;
    {value + value} noexcept -> True;
};

template <typename T>
void constrained(T value) requires Addable<T> && true || false {
    (void)value;
}

True auto deduced = 1;
decltype(auto) same = deduced;
decltype(deduced) copy = deduced;
auto plain = 1;

void call_with_default(int value = 1) {}
void c_style(int value, ...);
void takes_abstract(int (*)(int), int *, int[], int &);
int (parenthesized);
int (*function_pointer)(int);
int attributed [[maybe_unused]] = 1;

auto trailing() noexcept(true) -> int { return 1; }
void specified() noexcept {}

int helper(int value) { return value; }

void *operator new(size_t size) { return nullptr; }
void operator delete(void *pointer) { (void)pointer; }
void *operator new[](size_t size) { return nullptr; }
void operator delete[](void *pointer) { (void)pointer; }
int operator""_tag(unsigned long long number) { return static_cast<int>(number); }
int operator""_tag(const char *text, size_t length) {
    (void)text;
    return static_cast<int>(length);
}

namespace outer::inner {
int namespaced = 1;
}
inline namespace current {
int version = 1;
}
namespace {
int hidden = 1;
}
namespace alias = outer::inner;
using outer::inner::namespaced;
using namespace outer;

extern "C" int c_function(int value);
extern "C" {
int grouped(int value);
}
extern "C" int defined_c() { return 1; }
extern "C++" int defined_cpp() { return 1; }

[[nodiscard("keep")]] int compute();
[[gnu::unused]] int prefixed = 1;
[[using gnu: unused]] int marked = 1;
__attribute__((unused)) int gnu_unused = 1;

alignas(8) int aligned_slot = 1;
alignas(int) char aligned_raw[4];

constexpr int constant = 1;
constinit int ready = 1;
consteval int answer() { return 1; }
thread_local int local = 1;
static int internal = 1;
inline int header_value() { return 1; }
volatile int device = 1;

static_assert(sizeof(int) >= 1, "int is wide enough");
static_assert(true, "left" "right");
static_assert(true, R"msg(ok)msg");

struct Awaiter {
    int operator co_await() { return 1; }
};

void use_members(Host &object, Host *pointer) {
    int Host::*member_ptr = &Host::member;
    int (Host::*method_ptr)(int) = nullptr;
    int via_dot = object.*member_ptr;
    (object.*method_ptr)(1);
    pointer->~Host();
    object.method<int>(1);
    object.operator[](1);
    (void)via_dot;
}
