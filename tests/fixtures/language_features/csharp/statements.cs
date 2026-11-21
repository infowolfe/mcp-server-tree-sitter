namespace Feature.Statements
{
    public class Walker
    {
        public async System.Threading.Tasks.Task<int> Walk(int[] items, System.Collections.Generic.IAsyncEnumerable<int> stream)
        {
            int n = 1;
            const int limit = 8;
            using System.IDisposable resource = new Resource();
            await using System.IAsyncDisposable asyncResource = new AsyncResource();

            if (n > 0)
            {
                n = limit;
            }
            else
            {
                n = 0;
            }

            while (n > 0)
            {
                n--;
                continue;
            }

            do
            {
                n++;
            }
            while (n < 2);

            for (int i = 0, j = 1; i < limit; i++, j++)
            {
                n = i + j;
            }

            for (;;)
            {
                break;
            }

            foreach (int item in items)
            {
                n += item;
            }

            foreach (var (left, right) in Pairs())
            {
                n += left + right;
            }

            await foreach (var item in stream)
            {
                n += item;
            }

            lock (items)
            {
                n++;
            }

            checked
            {
                n = n + 1;
            }

            unchecked
            {
                n = n - 1;
            }

            using (resource)
            {
                n++;
            }

            await using (asyncResource)
            {
                n++;
            }

            try
            {
                throw new System.InvalidOperationException("stop");
            }
            catch (System.InvalidOperationException error) when (error.Message.Length > 0)
            {
                n++;
                throw;
            }
            catch
            {
                n--;
            }
            finally
            {
                n++;
            }

            switch (n)
            {
                case 1:
                    goto case 2;
                case 2:
                    goto default;
                default:
                    break;
            }

            switch (n)
            {
                case 2 when n > 0:
                    break;
                default:
                    break;
            }

            switch ((n, limit))
            {
                case (1, 8):
                    break;
            }

            if (n < 0)
            {
                goto start;
            }

            start:
            ;
            int Local<T>(T value) where T : class => 0;
            return n + Local<string>("feature");
        }

        public int ReadPinned(int seed)
        {
            unsafe
            {
                int local = seed;
                int* pointer = &local;
                return *pointer;
            }
        }

        public System.Collections.Generic.IEnumerable<int> YieldBreak(int n)
        {
            if (n < 0)
            {
                yield break;
            }

            yield return n;
        }

        public static System.Collections.Generic.IEnumerable<(int, int)> Pairs()
        {
            yield return (1, 2);
        }

        public sealed class Resource : System.IDisposable
        {
            public void Dispose()
            {
            }
        }

        public sealed class AsyncResource : System.IAsyncDisposable
        {
            public System.Threading.Tasks.ValueTask DisposeAsync() => default;
        }
    }
}
