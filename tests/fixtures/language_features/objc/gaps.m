@interface Root
- (void)selector; name;
@end
int[4] name;
typedef int[4] Row;
@interface Root (Extra, More)
@end
struct Holder { @defs(Other) };
void asm_demo(void) { __asm { mov eax, 1 } }
extern "C" { int linked; }
int * __restrict restricted;
int * __sptr signed_ptr;
int * __uptr unsigned_ptr;
int * __unaligned unaligned_ptr;
int __based(restricted) *based_ptr;
__declspec(dllexport) int exported;
__cdecl void cdecl_demo(void) { }
# +1 "file.m" 1 2
struct Marker { int name [[maybe_unused]]; };
