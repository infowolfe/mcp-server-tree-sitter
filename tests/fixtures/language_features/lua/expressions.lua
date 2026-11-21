local name = "name"
local text = "a"
local items = {1, 2}
local obj = {
  field = {10},
  method = function(self, value)
    return value
  end,
}
local f = function(...)
  return ...
end

local quoted = "hello\n\r\t\a\b\f\v\\\'\"\z  \n\0\65\065\x41\u{41}\u{1F600}"
local single = 'it\'s a "quote"\n'
local empty_double = ""
local empty_single = ''
local long = [[
long string
"quotes"
]]
local empty_long = [[]]
local eq_long = [=[ ]] ]=]
local eq2_long = [==[ ]=] ]==]

local nothing = nil
local no = false
local yes = true
local decimal = 0 + 1 + 42 + 1.0 + 1. + .5 + 1.5 + 1e10 + 1E10 + 1e+10 + 1e-10 + 1.5e-2 + 00 + 01
local hex = 0x1 + 0Xff + 0x1p2 + 0x1p+2 + 0x1p-2 + 0x1.8p-1 + 0x.8p1

local paren = (name)
local dotted = obj.field
local indexed = items[1]
local indexed_expr = items[1 + 1]
local indexed_call = f()[1]
local indexed_paren = (f)[1]
local dotted_call = f().field
local dotted_paren = (obj).field
local method_result = obj:method(1).field

f()
f(1, name)
f{1, 2}
f"string argument"
f'single argument'
f[[long argument]]
obj:method(1)
obj:method{1}
obj:method"text"
obj:method'more'
obj:method[[text]]
(f)()
f()()
f():method()

local fields = {
  1,
  2;
  name = 3,
  [4] = 5,
  [name] = 6,
}
local trailing_comma = {1, 2,}
local trailing_semi = {1; 2;}
local only_semi = {1;}
local empty_table = {}

local _not = not not yes
local _len = #text
local _neg = - -1
local _bnot = ~ ~1

local _or = yes or no
local _and = yes and no
local _lt = 1 < 2
local _le = 1 <= 2
local _eq = 1 == 1
local _ne = 1 ~= 2
local _ge = 2 >= 1
local _gt = 2 > 1
local _bor = 1 | 2
local _bxor = 1 ~ 2
local _band = 1 & 3
local _shl = 1 << 2
local _shr = 4 >> 1
local _add = 1 + 2
local _sub = 3 - 1
local _mul = 2 * 3
local _div = 4 / 2
local _idiv = 5 // 2
local _mod = 5 % 2
local _concat = text .. text .. "c"
local _pow = 2 ^ 3 ^ 2

return paren, dotted, indexed, indexed_expr, indexed_call, indexed_paren, dotted_call, dotted_paren, method_result, quoted, single, empty_double, empty_single, long, empty_long, eq_long, eq2_long, nothing, decimal, hex, fields, trailing_comma, trailing_semi, only_semi, empty_table, _not, _len, _neg, _bnot, _or, _and, _lt, _le, _eq, _ne, _ge, _gt, _bor, _bxor, _band, _shl, _shr, _add, _sub, _mul, _div, _idiv, _mod, _concat, _pow
