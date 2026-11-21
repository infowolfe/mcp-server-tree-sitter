# Anonymous functions. A bare fn/end is legal in the grammar.
fn end

fn -> 1 end

fn ->
  one = 1
  one
end

fn x -> x end

fn x, y -> {x, y} end

fn a: 1 -> a end

fn
  x when is_guard(x) -> x
  y when true ->
    z = y
    z
  _ -> nil
end

fn (x, y) -> x end

fn (x, y) when is_guard(x) -> {x, y} end

fn
  (x, y) when is_guard(x) -> x
  (x) -> x
end

# Parentheses are a block. A block holds expressions or stab clauses, not both.
(1)
(1; 2)
(
  1
  2
)
()

(x -> x)
(x -> x; y -> y)
(
  x ->
    y = x
    y
  y -> y
)
(x when is_guard(x) -> x)
((x, y) -> x)
((x, y) when is_guard(x) -> x)
