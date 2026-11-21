<?php
declare(ticks=1);

class FirstError extends \RuntimeException
{
}

class SecondError extends \RuntimeException
{
}

$a = true;
$b = [0 => 1];
$obj = new \stdClass();
$obj->name = 'n';
$items = ['k' => [1, 2], 0 => 'v'];

echo 1, 2;
$drop = 1;
unset($drop, $b[0], $obj->name);

function halt(int $code): void
{
    exit($code);
}

function haltBare(): void
{
    exit;
}

if ($a) {
    echo 1;
} elseif ($b) {
    echo 2;
} else {
    echo 3;
}

if ($a):
    echo 1;
elseif ($b):
    echo 2;
else:
    echo 3;
endif;

while ($a) {
    break 1;
}

while ($b) {
    continue 1;
}

while ($a):
    break;
endwhile;

do {
    echo 1;
} while ($a);

for ($i = 0, $j = 1; $i < 1; $i++, $j++) {
    echo $i;
}

for ($i = 0; $i < 1; $i++):
    echo $i;
endfor;

foreach ($items as $value) {
    echo $value;
}

foreach ($items as $key => &$value) {
    $value = 1;
}

foreach ($items as $key => list($first, $second)) {
    echo $first;
}

foreach ($items as &$value):
    echo $value;
endforeach;

switch ($a) {
    case 1:
        break;
    case 2;
        break;
    default:
        echo 0;
}

switch ($a):
    case 1:
        break;
    default:
        echo 0;
endswitch;

try {
    throw new \RuntimeException('x');
} catch (FirstError|SecondError $error) {
    echo $error->getMessage();
} catch (\RuntimeException) {
    echo 1;
} finally {
    echo 2;
}

function scopes(): void
{
    $b = 'a';
    global $a, $$b;
    static $count = 1, $other;
    $other = $count;
    echo $a ? '1' : '0';
    goto done;
    done:
    return;
}

declare(ticks=1) {
    echo 1;
}

declare(ticks=1):
    echo 1;
enddeclare;

;
