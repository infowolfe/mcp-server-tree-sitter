namespace Feature.Expressions
{
    public record Person(string Name, int Age);

    public class Calculator
    {
        public object Compute(int[] items, Person? person, System.Func<int, int>? callback)
        {
            int n = 1;
            int? maybe = null;
            n = n + 1 - 2 * 3 / 4 % 5;
            n += 1;
            n -= 1;
            n *= 1;
            n /= 1;
            n %= 1;
            n &= 1;
            n ^= 1;
            n |= 1;
            n <<= 1;
            n >>= 1;
            n >>>= 1;
            maybe ??= 0;
            bool flag = n > 0 && n < 10 || n == 1 && n != 2 || n >= 0 && n <= 9;
            int bits = (n & 1) | 2 ^ 3;
            int shifted = n << 1 >> 1 >>> 1;
            object coalesced = maybe ?? n;
            int chosen = flag ? n : 0;
            string text = person?.Name ?? "none";
            int indexed = items?[0] ?? 0;
            int element = items[0];
            object member = System.Console.Out;
            object casted = (object)n;
            object? ased = n as object;
            bool isType = (object)n is int;
            bool patterned = (object)n is > 0 and not 0 or < 10;
            int invoked = System.Math.Abs(n);
            n++;
            n--;
            string forgiven = text!;
            ++n;
            --n;
            int signed = -n + +n;
            bool inverted = !flag;
            int complemented = ~n;
            int checkedValue = checked(n + 1);
            int uncheckedValue = unchecked(n + 1);
            int fallback = flag ? n : throw new System.InvalidOperationException("missing");
            System.Func<int, int> explicitLambda = (int value) => value;
            System.Func<int, int> implicitLambda = value => value;
            System.Func<int, int> blockLambda = static value =>
            {
                return value;
            };
            System.Func<int, int> anonymous = delegate (int value)
            {
                return value;
            };
            System.Action bare = delegate
            {
                n++;
            };
            var created = new System.Collections.Generic.List<int>(1) { n };
            System.Collections.Generic.List<int> target = new();
            System.Collections.Generic.List<int> seeded = new(1) { n };
            int[,] ranked = new int[2, 3];
            int[] implied = new[] { 1, 2 };
            int[,] impliedRank = new[,] { { 1, 2 } };
            int[] collected = [n, ..items, 3,];
            var anonymousObject = new { Name = "ada", n };
            Person updated = (person ?? new Person("ada", 1)) with { Name = "grace", Age = n };
            int selected = n switch
            {
                > 0 when flag => 1,
                _ => 0,
            };
            int def = default;
            int typedDefault = default(int);
            System.Type type = typeof(int);
            System.Type open = typeof(System.Collections.Generic.List<>);
            int size = sizeof(int);
            var slice = items[1..^1];
            var openRange = items[..];
            var closed = items[0..];
            ref int slot = ref n;
            int parsed;
            _ = int.TryParse("1", out parsed);
            Invoke(name: n, extra: in n, slot: ref slot, output: out int declared);
            object awaited = Awaited(n);
            callback?.Invoke(n);
            return new object[]
            {
                n,
                flag,
                bits,
                shifted,
                coalesced,
                chosen,
                indexed,
                element,
                member,
                casted,
                ased,
                isType,
                patterned,
                invoked,
                forgiven,
                signed,
                inverted,
                complemented,
                checkedValue,
                uncheckedValue,
                fallback,
                explicitLambda,
                implicitLambda,
                blockLambda,
                anonymous,
                bare,
                created,
                target,
                seeded,
                ranked,
                implied,
                impliedRank,
                collected,
                anonymousObject,
                updated,
                selected,
                def,
                typedDefault,
                type,
                open,
                size,
                slice,
                openRange,
                closed,
                slot,
                parsed,
                declared,
                awaited,
            };
        }

        public static void Invoke(int name, in int extra, ref int slot, out int output)
        {
            output = name + extra + slot;
        }

        public static async System.Threading.Tasks.Task<int> Awaited(int value)
        {
            await System.Threading.Tasks.Task.Yield();
            return value;
        }
    }
}
