namespace Feature.UnsafeCode
{
    public class Pointers
    {
        public unsafe int Pin(int[] values)
        {
            int local = values.Length;
            int* pointer = &local;
            int* second = pointer + 1;
            int read = pointer->GetHashCode();
            delegate*<int, void> managed = default;
            delegate* unmanaged[Cdecl, SuppressGCTransition]<in int, ref int, int> native = default;
            delegate* managed<int, int> explicitManaged = default;
            System.Span<int> stacked = stackalloc int[2];
            System.Span<int> implied = stackalloc[] { 1, 2 };
            fixed (int* pinned = values)
            {
                local = *pinned;
            }

            System.TypedReference reference = __makeref(local);
            System.Type kind = __reftype(reference);
            int restored = __refvalue(reference, int);
            scoped ref int slot = ref local;
            return local + read + restored + kind.GetHashCode() + stacked.Length + implied.Length + slot
                + (managed == default ? 0 : 1)
                + (native == default ? 0 : 1)
                + (explicitManaged == default ? 0 : 1)
                + (second == default ? 0 : 1);
        }

        public void Take(scoped System.Span<int> values, ref readonly int source)
        {
            scoped ref readonly int view = ref source;
            values[0] = view;
        }
    }
}
