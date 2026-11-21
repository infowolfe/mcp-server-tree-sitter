namespace Feature.Patterns
{
    public class Shape
    {
        public int Length { get; init; }
        public int Width { get; init; }

        public void Deconstruct(out int length, out int width)
        {
            length = Length;
            width = Width;
        }
    }

    public class Matcher
    {
        public int Match(object value, int[] items, Shape shape)
        {
            if (value is int number and > 0 and not 1)
            {
                return number;
            }

            if (value is (1 or 2))
            {
                return 1;
            }

            if (value is Shape { Length: > 0, Width: >= 1 } named)
            {
                return named.Length;
            }

            if (value is Shape (1, 2) positional)
            {
                return positional.Length;
            }

            if (shape is { Length: 1 })
            {
                return shape.Length;
            }

            if (items is [1, .. var rest, 2] listName)
            {
                return rest.Length + listName.Length;
            }

            if (items is [.. var tail])
            {
                return tail.Length;
            }

            if (value is int _)
            {
                return 4;
            }

            (int, int) pair = (1, 2);
            int deconstructed = pair switch
            {
                var (left, right) => left + right,
            };
            return value switch
            {
                int => deconstructed,
                string text => text.Length,
                null => 0,
                _ => 6,
            };
        }
    }
}
