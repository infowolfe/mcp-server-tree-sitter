# Local calls, with and without parentheses, including trailing keywords.
greet()
greet(name)
greet(name, opts)
greet(name, key: 1, other: 2)
greet(1, key: 2,)
greet name
greet name, opts
greet key: 1, other: 2

# Remote calls.
Mod.fun()
Mod.fun(name)
name.fun(1)
name.fun 1
name.fun key: 1
:erlang.apply(mod, fun, args)

# do/end is a do_block child of the call, not a keyword pair.
local do
  1
end

local do
end

local 1 do
  2
end

local(1) do
  2
  3
end

Mod.fun do
  1
end

Mod.fun() do
  1
end

# Keyword do: is a pair, distinct from a do_block.
def greet(name), do: name
def Mod.fun(x), do: 1

# after, rescue, catch, and else are children of the do_block.
try do
  risky()
rescue
  error -> error
catch
  kind, reason -> {kind, reason}
else
  value -> value
after
  cleanup()
end

cond do
  true -> 1
  false -> 2
end

if true do
  1
else
  2
end

receive do
  {:msg, payload} -> payload
after
  0 -> :timeout
end
