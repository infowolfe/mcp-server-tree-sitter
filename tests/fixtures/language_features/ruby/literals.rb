=begin
Literal forms. These are values, not an import list.
=end
# A line comment is a different spelling of the same comment node.

name = "hello"
@name = name
$count = 1
@@count = 1
count = 1_000
hex = 0x1F
binary = 0b1010
octal = 0o755
floaty = 1.5
scientific = 1.5e-2
imag = 1i
imag_float = 1.5i
ratio = 1r
ratio_float = 1.5r
both = 1ri
flag = true
missing = nil
other = false
char = ?a
escaped_char = ?\n
symbol = :hello
text = "hello\n#{name}"
short = "#@name #$count #@@count"
delimited = :"hello\n#{name}"
command = `echo #{name}`
words = %w(hello world)
words_i = %W(hello\n #{name})
syms = %i(hello world)
syms_i = %I(hello #{name})
chained = "hello" "world"
pattern = /hello\n#{name}/
kwargs = {name: 1, "key": 2, :sym => 3}
expanded = {**kwargs, name:}
items = [1, *words]
labeled = [key: 1]
global_name = $stdout
;
spare = 2
