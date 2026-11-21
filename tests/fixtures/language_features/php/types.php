<?php

#[\Attribute(\Attribute::TARGET_ALL | \Attribute::IS_REPEATABLE)]
class Mark
{
    public function __construct(public int $value = 0, public bool $name = false)
    {
    }
}

const GREETING = 'hello';

interface Left
{
}

interface Right
{
}

interface Extra
{
}

class Pair implements Left, Right
{
}

interface Second
{
    public function ping(): void;
}

interface Third
{
    public string $label { get; set; }
}

#[Mark]
interface First extends Second, Third
{
    public function greet(string $name): string;
}

interface Color
{
}

trait Alpha
{
    public function greet(string $name): string
    {
        return $name;
    }
}

trait Beta
{
    public function greet(string $name): string
    {
        return $name;
    }

    public function other(): void
    {
    }
}

#[Mark(1, name: true)]
#[Mark]
abstract class Base implements Second
{
    #[Mark]
    public const string NAME = 'base';

    final public const int CODE = 1;

    var $legacy = null;

    public int $plain = 1;

    public readonly string $fixed;

    public private(set) int $id = 0;

    protected(set) string $label = 'l';

    public(set) string $title = 't';

    public int $hooked {
        get => $this->hooked;
        final set(int $value) {
            $this->hooked = $value;
        }
    }

    public $ref {
        &get {
            return $this->legacy;
        }
    }

    public static int $count = 1;

    /** @var list<int> */
    public array $items = [];

    abstract public function greet(string $name): string;

    abstract public function ping(): void;

    public function __construct(
        #[Mark]
        public readonly string $name = 'n',
        private int $hits = 1,
    ) {
        $this->fixed = 'f';
    }

    final public static function make(): static
    {
        return new static();
    }
}

class Simple
{
    use Alpha;
}

final class Child extends Base implements Third
{
    use Alpha, Beta {
        Alpha::greet insteadof Beta;
        Beta::greet as protected shown;
        Beta::other as public;
    }

    public string $label = 'child';

    public function greet(string $name): string
    {
        return $name;
    }

    public function ping(): void
    {
    }

    public function &item(): array
    {
        return $this->items;
    }

    public function scopes(string $name): string
    {
        $self = self::NAME;
        $dynamic = self::{'NAME'};
        $prop = self::$count;
        $parent = parent::make();
        $late = static::make();
        $code = $late::CODE;
        $again = $parent::CODE;

        return $self . $dynamic . $prop . $code . $again . $name;
    }
}

readonly class Box
{
    public function __construct(public int $n)
    {
    }
}

class Implementor implements First
{
    public string $label = 'i';

    public function ping(): void
    {
    }

    public function greet(string $name): string
    {
        return $name;
    }
}

#[Mark]
enum Suit: string implements Color
{
    #[Mark(1)]
    case Hearts = 'H';
    case Spades = 'S';

    public function label(): string
    {
        return $this->value;
    }
}

enum Pure
{
    case Red;
    case Blue;
}

function &take(
    #[Mark]
    string $name = 'n',
    ?int $count = null,
    string|int|null $mixed = null,
    string|false $flag = false,
    Left&Right $both,
    (Left&Right)|Extra $dnf,
    callable $cb,
    iterable $items = [],
    &...$rest,
): never {
    $cb($name, $count, $mixed, $flag, $both, $dnf, $items, ...$rest);
    throw new \RuntimeException($name);
}

function both(): Left&Right
{
    return new Pair();
}
