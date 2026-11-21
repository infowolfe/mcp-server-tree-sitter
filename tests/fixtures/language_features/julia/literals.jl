# Literals, strings, commands, quotes, and comments.

#= Block comment, including a #= nested =# comment. =#

const answer = 42
const bits = 0b1010
const octal = 0o755
const hex = 0xFF
const grouped = 1_000
const ratio = 1.0
const trailing = 1.
const leading = .5
const scientific = 1.5e-3
const exponent = 1e10
const float32 = 1.0f0
const hex_float = 0x1.8p2
const hex_pow = 0x1p0
const flag = true
const other = false
const letter = 'a'
const newline_char = '\n'
const name = "world"
const greeting = "hello $name"
const summed = "sum $(answer + 1)"
const escaped = "\n\t\\\"\x41\u03B1\101"
const triple = """
hello
world
"""
const interpolated_triple = """value $(answer)"""
const command = `echo $name`
const command_expr = `echo $(name)`
const command_block = ```
echo hi
```
const pattern = r"a+"i
const raw_text = raw"\n"
const raw_block = raw"""a
b"""

macro q_cmd(body, flags...)
    return body
end

q`echo hi`
q```
echo hi
```

sym = :foo
quoted_symbol = :foo
quoted_int = :1
quoted_call = :(1 + 2)
quoted_operator = :(+)
quoted_block = quote
    $sym
    $(answer + 1)
end
