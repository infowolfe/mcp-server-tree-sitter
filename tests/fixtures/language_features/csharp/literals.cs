namespace Feature.Literals
{
    public class Samples
    {
        public object Values()
        {
            char letter = 'a';
            char escaped = '\n';
            char unicode = '\u0041';
            char hex = '\x41';
            int plain = 1_000;
            int hexNumber = 0xFF_00;
            int binary = 0b1010_1111;
            uint unsigned = 1u;
            long wide = 1L;
            ulong both = 1ul;
            double real = 1.5e-2;
            float suffix = 1.0f;
            decimal money = 1.2m;
            double leading = .5;
            double exponent = 1e10;
            string text = "hello\n\u0041\x41";
            string verbatim = @"line
""quoted""";
            string raw = """
                hello
                """;
            int utf8Count = "bytes"u8.Length;
            string interpolated = $"value {plain,4:x2} {{literal}}";
            string verbatimInterpolated = $@"verb {plain}";
            string rawInterpolated = $"""
                raw {plain}
                """;
            bool yes = true;
            bool no = false;
            object nothing = null;
            _ = "discarded";
            return new object[]
            {
                letter,
                escaped,
                unicode,
                hex,
                plain,
                hexNumber,
                binary,
                unsigned,
                wide,
                both,
                real,
                suffix,
                money,
                leading,
                exponent,
                text,
                verbatim,
                raw,
                utf8Count,
                interpolated,
                verbatimInterpolated,
                rawInterpolated,
                yes,
                no,
                nothing,
            };
        }
    }
}
