/* MSVC C extensions that the grammar models as their own nodes. */

void *allocation;

__declspec(dllimport) int imported(int name);

struct __declspec(dllexport) Exported {
    int value;
};

int __based(allocation) * __restrict __uptr __sptr __unaligned qualified_pointer;

__stdcall int defined_stdcall(int name) {
    return name;
}

int guarded(int value) {
    __try {
        if (!value) {
            __leave;
        }
        return value;
    } __except (value) {
        return 0;
    }
}

int guarded_finally(int value) {
    __try {
        return value;
    } __finally {
        value = 0;
    }
}
