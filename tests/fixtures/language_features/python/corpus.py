"""Legal Python 3.12 program whose parse covers the tree-sitter Python grammar.

Python 2 ``print`` and ``exec`` statements live in ``legacy.py``. They are the
only productions of ``print_statement``, ``chevron``, and ``exec_statement``.
"""

from __future__ import annotations

import os.path as osp
from os import *
from os import path as stdpath

# A line comment is an extra. The backslash is a line continuation, not an escape.
value = 1 + 2  # inline comment

flags = 0b1010
mask = 0o755
code = 0x1F
big = 1_000
imag = 1j
real = 1.5
sci = 1.5e-2
imag_float = 2.5j
enabled = True
disabled = False
empty = None
sentinel = ...
path = "root"
dest = "out"
key = "k"
items = [1, *([2, 3])]
mapping = {key: value, "extra": 1}
unique = {1, 2, *items}
pair = (1, 2)
grouped = (count + 1) if False else (value + 1)
count = 1
label: str = "name"
unbound: int
member: list[int].Iterator
union: list[int] | dict[str, int]
text = "line\n\x41\u0041\N{SNOWMAN}"
raw = r"\n"
blob = b"bytes"
joined = "abcdef"
shown = f"value={label!r} {count:02d} {real:{big}.{code}} braces {{ok}}"
# A bare comma expression is a tuple_expression, not an assignment.
left, right

type Pair[T: int, *Ts, **P] = list[T] | dict[str, T]
type Member = list[int].Iterator


def deco(func):
    return func


class Base:
    def method(self):
        return self


class Box[T](Base):
    def __init__(self, value: T) -> None:
        self.value = value

    def greet(self, name: str = "name") -> str:
        return name


def gather[T: int, *Ts, **P](
    pos,
    /,
    normal: int,
    default: int = 1,
    *args: *Ts,
    keyword: str,
    typed_default: int = 2,
    **kwargs: str,
) -> list[int] | dict[str, int]:
    return [pos, normal, default, keyword, typed_default]


def keyword_only(pos, /, normal, *, required, optional=1):
    return (pos, normal, required, optional)


def generate(source):
    yield 1
    yield from source
    captured = yield 2


def outer():
    name = 1

    def inner():
        nonlocal name
        global other
        name = 2
        return name

    return inner


async def consume(agen, cm):
    async with cm as handle:
        async for item in agen:
            await handle
    return [item async for item in agen if item]


@deco
@deco(1)
def wrapped(name: str) -> str:
    return name


@deco
class Marked(Base):
    pass


def stub() -> ...:
    return ...


mapper = lambda value, scale=1, *extra, **opts: value
zero = lambda: 0

first, *rest, last = items
[head, tail] = items[0], items[1]
(left, right) = pair
obj = Base()
obj.attr = osp.join(stdpath, path)
window = items[1:2:3]
mixed = items[0, 1:2]
items[0] = 1
items[1:2] = [3]
count += 1
count <<= 1
left = right = count
sign = -1 if count < 0 else 1
flag = (not items and count > 0) or count is None
bits = ~count + -1 * +2
shifted = (count << 1) >> 1
masked = (count & 1) | 2 ^ 3
divided = count / 2 // 2 % 2**1
product = items @ items
compared = 0 < count <= 10 != -1
missing = count not in items and count is not None
squares = [n * n for n in items if n]
pairs = {n: n * n for n, _extra in [(1, 2)] if n}
chosen = {n for n in items if n}
total = sum(n for n in items if n)
called = wrapped(path, *items, key=label, **mapping)
assert count, "missing"
temp = [1, 2]
del temp[0], obj.attr

if count < 0:
    sign = -1
elif count == 0:
    sign = 0
else:
    sign = 1

if captured := count:
    captured += 1

for item in items:
    if not item:
        continue
    break
else:
    pass

while count:
    count -= 1
    if count:
        continue
    break
else:
    pass

for a, b in [(1, 2)]:
    pass

try:
    raise ValueError("bad")
except ValueError as err:
    raise RuntimeError("wrap") from err
else:
    pass
finally:
    pass

try:
    pass
except* ErrorGroup as grouped:
    grouped = grouped

with open(path) as src, open(dest) as dst:
    src.read()

match value:
    case 1 + 2j:
        pass
    case -1.5 + 2j:
        pass
    case Point(1, x=2) as bound if enabled:
        pass
    case module.Point(x=1):
        pass
    case [head, *rest, last]:
        pass
    case (left, right):
        pass
    case [*head, tail]:
        pass
    case (*head, tail):
        pass
    case {"k": captured, 1: other, **rest}:
        pass
    case {**rest}:
        pass
    case 0 | 1 | None:
        pass
    case "ab":
        pass
    case math.pi:
        pass
    case -3:
        pass
    case 1.5:
        pass
    case True:
        pass
    case False:
        pass
    case _:
        pass
