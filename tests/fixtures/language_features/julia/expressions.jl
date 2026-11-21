# Operators, calls, arrays, comprehensions, and functions.

n = 2
two_n = 2n
float_n = 2.5n
paren_n = 2(n + 1)
z = 1 + 2im
z_adj = z'
z_times = z'n

inc = x -> x + 1
add = (x, y) -> x + y
typed_inc = x::Int -> x + 1
zero = () -> 0
inc(1)
add(1, 2)
typed_inc(1)
zero()

xs = [10, 20, 30]
xs[1]
xs[1:2]
xs[[1, 3]]
matrix = [1 2; 3 4]
matrix[1, 2]
row = [1 2 3]
vector = [1, 2, 3,]
empty = []
named = (a = 1, b = 2)
grouped = (1 + 2)
block_expr = (1; 2; 3)
empty_tuple = ()
one_tuple = (1,)
pair = (1, 2)
keyword_tuple = (; name = "world")

squares = [i^2 for i in 1:3 if i > 1]
gen = (i for i in 1:3 if i > 1)
collect(gen)
grid = [i + j for i in 1:2, j in 1:2]
nested = [i * j for i in 1:2 for j in 1:2]

abs.([-1, 0, 1])
(+).([1, 2], [3, 4])
(+)(1, 2)
sin(0.0)

flag = true ? 1 : 0
span = 1:10
stepped = 1:2:10

1 + 2
1 - 2
2 * 3
4 / 2
5 % 2
2^3
5 ÷ 2
1 // 2
1 << 1
4 >> 1
1 < 2 <= 3
1 == 1
1 != 2
1 === 1
1 !== 2.0
true && false
false || true
1 => 2
1 |> abs
1 in [1, 2]
1 isa Int
Integer <: Any
Any >: Int
[1.0 0.0; 0.0 1.0] \ [1.0, 2.0]
1 .+ 2
!false
-1
+1
√4
~0x0f
Vector{<:Integer}
Vector{>:Integer}
Dict{String, Int}

count = 10
count += 1
count -= 1
count *= 2
count ÷= 2
count %= 3
count ^= 2
bits = 1
bits <<= 1
bits >>= 1
bits |= 2
bits &= 3
rational = 1
rational //= 2
vec = [1, 2, 3]
vec .+= 1
vec .= 0

function show_splat(a, rest...)
    return a, rest
end

show_splat(1, 2, 3)
packed = [1, 2, 3]
show_splat(packed...)
head, tail... = (1, 2, 3)
splatted = [0, packed...]

function with_do(f)
    return f(1)
end

function with_do2(f)
    return f(1, 2)
end

with_do() do x
    x + 1
end

with_do2() do x, y
    x + y
end

field = :x
struct Point
    x::Int
    y::Int
end
p = Point(1, 2)
p.x
quote
    p.$field
end
