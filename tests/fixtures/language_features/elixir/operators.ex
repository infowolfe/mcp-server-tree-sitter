# Unary operators and captures.
+1
-1
!true
^pinned
~~~bits
not false
@attribute
&1
&(name + 1)
&(&1 + &2)
&Mod.fun/1
&Mod.+/2

# Nullary range operator. This is an operator_identifier, not a binary range.
..

# Operator identifiers with explicit arity.
+/2
@ / 1
& / 1
not / 1
not in / 2
* / 2
-> / 2
:: / 2
& / / 2
(-> / 2)
(-> / / 2)
h +/2

# Binary operators, including the two-word "not in" operator.
left = right
left || right
left ||| right
left or right
left && right
left &&& right
left and right
left == right
left != right
left =~ right
left === right
left !== right
left < right
left > right
left <= right
left >= right
left |> pipe()
left <<< right
left >>> right
left <<~ right
left ~>> right
left <~ right
left ~> right
left <~> right
left <|> right
left in right
left not in [1, 2]
left ^^^ right
left // right
left ++ right
left -- right
left +++ right
left --- right
left <> right
left + right
left - right
left * right
left / right
left ** right
left .. right
1 .. 2 // 3
left when right
left when key: 1
left :: right
left | right
left | key: 1
left => right
left <- right
left \\ right

# A dot expression has an alias or a tuple on the right. A remote call's
# target is also a dot, including the anonymous form with no right child.
name.Mod
name.{}
name.{1, 2}
name.Mod.Child
name.bar
name.do
name.nil
name.+
name.()
name.bar()
name."fun"(1)
name.'fun'(1)
Mod.fun(1)
:erlang.apply(1, 2, 3)
foo()()
foo(1)(2)
name.bar(1)(2)

# Access calls. The opening bracket is immediate.
name[key]
name[0]
name[0][1]
map[:atom]
list[1 + 2]
