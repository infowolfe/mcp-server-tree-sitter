# Calls, assignments, and operators. require is a call, so it is not used here.

items = [1, 2, 3]
flag = true
count = 0
name = "a"
kwargs = {name: 1}
blk = proc { nil }

items.each { |item, optional = 1, *rest, key:, **kwargs, &blk; local| item }
items.each do |item|
  break item
  next item
end
items[0] { |item| item }
items.each(&blk)

adder = ->(left) { left }
bare = -> right { right }
empty_lambda = -> { 1 }
block_lambda = ->(left) do
  left
end

grouped = (1 + 2)
neg = -1**2
pos = +count
flipped = ~count
not_flag = !flag
word = not false
parenthesized_not = not(false)
check = defined?(items)
defined? items
scoped = ::Object
nested = Box::Inner
built = Array::new
safe = items&.first
sum = 1 + 2
diff = 1 - 2
prod = 1 * 2
quot = 1 / 2
mod = 1 % 2
exp = 1**2
bit_and = 1 & 2
bit_or = 1 | 2
bit_xor = 1 ^ 2
shifted = 1 << 2
compared = 1 <=> 2
equal = 1 == 2
same = 1 === 2
match = name =~ /a/
nomatch = name !~ /a/
lt = 1 < 2
gt = 1 > 2
le = 1 <= 2
ge = 1 >= 2
and_word = true and false
or_word = true or false
and_sym = flag && true
or_sym = flag || false
closed = 1..2
open_end = 1..
open_begin = ..1
exclusive = 1...2
choice = flag ? 1 : 0
count += 1
count ||= 1

left, right = 1, 2
spread = 1, 2
head, *rest = items
first, (mid, tail) = 1, [2, 3]
*only = items
items[0] = 1
items[0] += 1
value = items[0, 1]
called = 1.+(2)
target = proc { |*args, **extra| extra }
target.call(*items, **kwargs, key: 1)

def forwarded(...)
  target(...)
end
