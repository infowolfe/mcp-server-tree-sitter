# Integers: decimal, separators, and non-decimal bases.
0
1
1_000
0b1010_0101
0o755
0xFF_ff

# Floats, including scientific notation.
0.0
1.0
3.14
1_000.5
1.0e10
1.0e-10
2.5E+2

# Character literals. ?\\ is a backslash; ?\n is a newline character.
?a
?\n
?\s
?\\
??

# Booleans and nil.
true
false
nil

# Identifiers, including unused names, punctuation, and the ellipsis token.
name
_unused
ok?
ok!
__MODULE__
...

# Aliases. A dotted module name is one alias token, not a dot expression.
Foo
Foo.Bar
Foo.Bar.Baz

# Atoms.
:atom
:_az_AZ_19_
:nonode@nohost
:bang!
:question?

# Operator atoms and special atom literals. Kept in a list so each colon
# stays attached to its operator token.
[
  :~~~,
  :~>>,
  :~>,
  :|||,
  :||,
  :|>,
  :|,
  :>>>,
  :>=,
  :>,
  :=~,
  :===,
  :==,
  :=,
  :<~>,
  :<~,
  :<|>,
  :<>,
  :<=,
  :<<~,
  :<<<,
  :<-,
  :<,
  :+++,
  :++,
  :+,
  :^^^,
  :^,
  :&&&,
  :&&,
  :&,
  :\\,
  :/,
  :**,
  :*,
  :@,
  :..,
  :.,
  :!==,
  :!=,
  :!,
  :::,
  :->,
  :---,
  :--,
  :-,
  :...,
  :%{},
  :{},
  :%,
  :<<>>,
  :..//
]

# Quoted atoms, including escapes and interpolation.
:"atom ?? !! ' \n"
:'atom ?? !! " \n'
:"hey #{name}!"
:'hey #{name}!'

# Strings. Escape sequences and interpolation split quoted content.
"plain"
""
"line\nnext\t\r\e\\\x3f\x{3f}\u0065\u{1F600}"
"interp #{name} and #{1 + 2}"
"empty #{}"

"""
hello #{name}
world
"""

# Charlists, single-line and heredoc.
'plain'
''
'escape \n \x41'
'interp #{name}'

'''
charlist #{name}
'''
