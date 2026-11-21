-- Number tokens this grammar accepts and Lua 5.5 rejects.
-- LuaJIT cdata suffixes and imaginary literals. Binary 0b/0B does not
-- parse: the lexer leaves an ERROR, so those spellings are not here.
local cdata = 1LL + 1ll + 1ULL + 1ull + 1Ull + 1uLL + 0x1LL + 0x1ULL
local imag = 1i + 1I + 1.5i + .5i + 1.i + 0x1i + 0x1.8p1i
return cdata, imag
