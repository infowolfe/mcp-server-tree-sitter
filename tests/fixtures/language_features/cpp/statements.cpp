#include <coroutine>

void branch(int ready, int code) {
    if (ready) {
        return;
    } else if (int seed = 0; seed) {
        return;
    } else {
        [[likely]] if (ready) {
            return;
        }
    }
    switch (code) {
    case 1:
        break;
    case 2:
        break;
    default:
        break;
    }
    switch (int value = 1) {
    case 1:
        return;
    default:
        break;
    }
}

void loops(int ready) {
    for (int index = 0, other = 1; index < 1; ++index, ++other) {
        break;
    }
    for (int item : {1, 2}) {
        continue;
    }
    for (int seed = 0; int item : {1, 2}) {
        (void)seed;
        (void)item;
    }
    while (ready) {
        break;
    }
    do {
        continue;
    } while (ready);
}

void jump(int ready) {
    if (!ready) {
        goto done;
    }
    return;
done:
    return;
}

int convert_try() try {
    throw 1;
} catch (const int &error) {
    return error;
} catch (...) {
    return 0;
}

struct Task {
    struct promise_type {
        Task get_return_object() { return {}; }
        std::suspend_never initial_suspend() { return {}; }
        std::suspend_never final_suspend() noexcept { return {}; }
        void return_value(int) {}
        void unhandled_exception() {}
        std::suspend_never yield_value(int) { return {}; }
    };
};

struct Ready {
    bool await_ready() const { return true; }
    void await_suspend(std::coroutine_handle<>) const {}
    int await_resume() const { return 1; }
};

Task generator(int ready) {
    co_await Ready{};
    co_yield ready;
    co_return ready;
}

struct Pair {
    int first;
    int second;
};

void bind() {
    Pair pair{1, 2};
    auto [first, second] = pair;
    (void)first;
    (void)second;
}

void capture(int other) {
    auto copy = [=] { return other; };
    auto ref = [&, other] { return other; };
    auto init = [alias = other]() mutable { return alias; };
    (void)copy;
    (void)ref;
    (void)init;
}

struct Captured {
    int member;
    int read(int other) {
        auto by_pointer = [this, &other] { return member + other; };
        auto by_copy = [*this, alias = other]() mutable { return member + alias; };
        return by_pointer() + by_copy();
    }
};

auto generic_lambda = []<typename T>(T name) constexpr noexcept -> T
    requires true { return name; };
auto static_lambda = []() static { return 1; };
auto consteval_lambda = []() consteval { return 1; };
auto typed_lambda = [](int name) -> int { return name; };
auto simple_lambda = [] { return 1; };
