#define FEATURE
#undef RETIRED

#region Region body
#endregion Region body

#line 40 "preprocessor.cs"
#line default
#line hidden
#line (1, 1) - (2, 2) 3 "preprocessor.cs"

#pragma warning disable CS0168, 0168
#pragma warning restore
#pragma checksum "preprocessor.cs" "{12345678-1234-1234-1234-1234567890ab}" "00112233"

#nullable enable
#nullable disable annotations
#nullable restore warnings

#warning review this fixture
#error fixture marker is intentional syntax

namespace Feature.Preprocessor
{
#if !FEATURE && (OTHER != true)
    public class Hidden
    {
        public int Value;
    }
#elif FEATURE || true
    public class Shown
    {
        public int Value;
    }
#else
    public class Other
    {
        public int Value;
    }
#endif

    public class Choice
    {
        public int Value =
#if FEATURE
            1
#elif OTHER
            2
#else
            3
#endif
            ;

#if DEBUG
        [System.Obsolete]
#endif
        public int Marked { get; set; }
    }
}

// line comment keeps the comment node
/* block comment keeps the other comment form */
