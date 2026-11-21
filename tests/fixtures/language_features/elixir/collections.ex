# Lists. Keywords must trail; a keyword followed by a positional item is an error.
[]
[1, 2, 3]
[1, 2,]
[1 | tail]
[head | []]
[1, {:c, 1}, a: 1, b: 2]
[a: 1, a_b@12?: 2, A_B@12!: 3, Mod: 4, __struct__: 5]
[a: 1,]
[~~~: 1, ==: 2, >: 3]
[...: 1, %{}: 2, {}: 3, %: 4, <<>>: 5, ..//: 6]
[not: 1, and: 2]
[nil: 1, true: 2]
[
  "key1 ?? !! ' \n": 1,
  'key2 ?? !! " \n': 2
]
[
  "hey #{name}!": 1,
  'hey #{name}!': 2
]

# Tuples.
{}
{1, 2}
{1, 2,}
{:ok, value}
{key: 1, other: 2}

# Bitstrings. :: is an ordinary binary operator in this grammar.
<<>>
<<1, 2>>
<<1, 2,>>
<<1::8, 2::size(4)>>
<<value, rest::binary>>
<<1, unit: 8>>

# Maps. Non-empty contents are a map_content node.
%{}
%{a}
%{a, b}
%{key: 1, other: 2,}
%{1 => 2, 3 => 4}
%{"a" => 1, b: 2, c: 3}
%{map | key: 1, other: 2}
%{map | "name" => "Jane"}

# Structs. The name between % and { is the struct node.
%User{}
%User{a: 1, b: 2}
%User{:a => 1, "b" => 2, c => 3}
%User{"a" => 1,}
%User{user | name: "Jane", email: "jane@example.com"}
%User{user | "name" => "Jane"}
%_{}
%name{}
%^name{}
%__MODULE__{}
%__MODULE__.Child{}
%:"Elixir.Mod"{}
%fun(){}
%Mod.fun(){}
%fun.(){}
