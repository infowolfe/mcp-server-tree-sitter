<?php
namespace Foo
{
    class Bar
    {
        public const VALUE = 1;

        public static function make(): self
        {
            return new self();
        }
    }

    class Gamma
    {
    }

    class Delta
    {
    }

    function bar(): void
    {
    }

    function run(): void
    {
    }

    function stop(): void
    {
    }

    const ALPHA = 1;
    const ONE = 1;
    const TWO = 2;
}

namespace Absolute
{
    class Name
    {
    }
}

namespace Vendor\Package
{
    use Foo\Bar as Baz;
    use function Foo\bar as baz;
    use const Foo\ALPHA as BETA;
    use Foo\{Gamma, Delta as Epsilon};
    use function Foo\{run, stop as halt};
    use const Foo\{ONE, TWO as DOS};
    use \Absolute\Name;

    class Bar
    {
        public const VALUE = 1;

        public static function make(): self
        {
            return new self();
        }
    }

    $qualified = new \Foo\Bar();
    $absolute = new \Foo\Bar();
    $relative = new namespace\Bar();
    $relativeCall = namespace\Bar::make();
    $relativeConst = namespace\Bar::VALUE;
    $imported = new Name();
    $grouped = new Gamma();
    $aliased = new Epsilon();
    baz();
    halt();
    $constants = BETA + DOS;

    $loaded = include 'extra.php';
    $loadedOnce = include_once 'extra.php';
    $required = require 'extra.php';
    $requiredOnce = require_once 'extra.php';
}
