<?php

#[\Attribute(\Attribute::TARGET_ALL | \Attribute::IS_REPEATABLE)]
class Tag
{
    public function __construct(public int $value = 0, public bool $name = false)
    {
    }
}

class Sample
{
    public const BAR = 1;

    public int $p = 1;

    public function m(int $value = 0): int
    {
        return $value;
    }

    public static function bar(int $value = 0): int
    {
        return $value;
    }
}

function total(int $name, int $array = 0): int
{
    return $name + $array;
}

$name = 'p';
$constName = 'BAR';
$dir = '.';
$a = 1;
$b = 2;
$c = 3;
$d = 4;
$e = 5;
$obj = new Sample();
$arr = [0 => 'z', -1 => 'n'];
$fn = strlen(...);
$source = [0 => 1, 1 => 2, 2 => 3, 'k' => 4, 'm' => 5];
$rest = [4];
$pieces = [1, 2];
$code = 1;
$ok = false;
$className = \stdClass::class;

$integer = 42;
$zero = 0;
$hex = 0x1A;
$binary = 0b1010;
$octal = 0o77;
$separated = 1_000;
$float = 1.5;
$scientific = 1.2e-3;
$flag = true;
$other = false;
$empty = null;

$plain = 'it\'s \\ ok';
$binaryPlain = b'bin';
$encapsed = "hi\n\t\u{41} {$name} {$obj->p} {$arr[0]} {$arr[-1]}";
$binaryEncapsed = b"enc $name";

$here = <<<EOT
hello\n$name
EOT;

$now = <<<'NOW'
plain
NOW;

$shell = `ls $dir`;

$dynamic = $$name;
$curly = ${$name};

$assigned = $a = 1;
$alias = $a =& $b;
$a += 1;
$a .= 'x';
$a ??= 2;
$neg = -$a;
$not = !$a;
$pos = +$a;
$bitnot = ~$a;
$inc = ++$a;
$post = $a++;
$ternary = $a ? $b : $c;
$elvis = $a ?: $c;
$coalesce = $a ?? $b;
$spaceship = $a <=> $b;
$concat = $a . $b;
$piped = $name |> strlen(...);
$instance = $obj instanceof \stdClass;
$logic = $a and $b or $c xor $d;
$bools = $a && $b || $c;
$bits = ($a & $b) | ($a ^ $b);
$shift = $a << 1 >> 1;
$math = $a + $b - $c * $d / $e % 2 ** 3;
$compare = $a == $b && $a === $b && $a != $c && $a <> $c && $a !== $c;
$ordered = $a < $b && $a > $b && $a <= $b && $a >= $b;

$paren = ($a);
$printed = print $a;
$printedCall = print($a);
$cloned = clone $obj;
$clonedParen = clone ($obj);
$suppressed = @strlen($name);
$included = (string) include 'extra.php';

$asInt = (int) $a;
$asInteger = (integer) $a;
$asBool = (bool) $a;
$asBoolean = (boolean) $a;
$asFloat = (float) $a;
$asDouble = (double) $a;
$asString = (string) $a;
$asArray = (array) $a;
$asObject = (object) $a;

$named = total(name: 1, array: 2);
$unpacked = total(...$pieces);
$variableCall = $fn($name);
$memberCall = $obj->m($a);
$nullsafeCall = $obj?->m($a);
$scopedCall = Sample::bar($a);
$member = $obj->p;
$memberVar = $obj->$name;
$memberExpr = $obj->{$name};
$nullsafeMember = $obj?->p;
$subscript = $arr[0];
$append = $arr[] = 1;
$stringIndex = 'hi'[0];
$arrayIndex = [1, 2][0];
$dynamicConst = Sample::{'BAR'};
$dynamicConstVar = Sample::{$constName};

$callable = strlen(...);
$memberCallable = $obj->m(...);
$scopedCallable = Sample::bar(...);

$created = new \stdClass();
$createdBare = new \stdClass;
$createdVar = new $className();
$anon = new #[Tag(1)] class (1) extends \stdClass {
    public function __construct(public int $n = 1)
    {
    }
};

$list = list($left, , $right) = $source;
$keyedList = list('k' => $left, 'm' => &$right) = $source;
[$dest, &$refDest] = $source;
['k' => $namedDest] = $source;

$built = array(1, 'k' => 2, &$a, ...$rest,);
$short = [1, 'k' => &$a, ...$rest];

$label = match ($code) {
    1, 2, => 'low',
    3 => 'mid',
    default => 'high',
};

$thrown = $ok ? $name : throw new \RuntimeException('no');

$closure = #[Tag(1)] static function &(string $name) use ($a, &$b): string {
    return $name;
};

$arrow = #[Tag] static fn &(string $name): string => $name;

$fail = fn (string $label): never => throw new \RuntimeException($label);

function generate(string $label): \Generator
{
    yield $label;
    yield $label => $label;
    yield from [1, 2];

    return $label;
}
