// Vendor and historical forms. The grammar models each as its own node.
struct __declspec(dllexport) Exported {};

int __cdecl cdecl_called(int value);
int __stdcall stdcall_called(int value);
int __fastcall fastcall_called(int value);
int __thiscall thiscall_called(int value);
int __clrcall clrcall_called(int value);
int __vectorcall vectorcall_called(int value);
int __declspec(noinline) decorated(int value);

int __based(base) *__restrict __uptr based_pointer;
int *__sptr __unaligned signed_pointer;
int *_unaligned unaligned_pointer;

void seh_demo() {
    __try {
        __leave;
    } __except (1) {
    }
    __try {
    } __finally {
    }
}

void asm_demo(int source) {
    int destination = 0;
    asm volatile inline(
        "add %0, %1"
        : [destination] "=r"(destination)
        : [source] "r"(source)
        : "rax", "memory");
    asm goto("jmp %l0" : : [source] "r"(source) : : done_label);
done_label:
    return;
}

void asm_simple() { __asm__ __volatile__("nop"); }

int pick_generic(int value) { return _Generic(value, int : 1, char : 2); }

void extended(int value) { __extension__(value + 1); }

void dynamic_exception() throw(int) {}

struct __attribute__((packed)) Packed {
    int value;
};
