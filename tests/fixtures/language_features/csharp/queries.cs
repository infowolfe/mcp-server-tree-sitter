using System.Linq;

namespace Feature.Queries
{
    public class Lookup
    {
        public System.Collections.Generic.IEnumerable<int> Run(int[] left, int[] right)
        {
            var grouped =
                from int item in left
                join int other in right on item equals other into matches
                from match in matches
                let doubled = item * 2
                where item > 0
                orderby item ascending, doubled descending
                group item by doubled;

            return
                from bucket in grouped
                select bucket.Key;
        }
    }
}
