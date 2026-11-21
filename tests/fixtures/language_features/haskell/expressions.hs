module Corpus.Expressions where

value = 1
neg = -value
negLit = -1
app = f x
tyApp = f @Int
exTy = f (type Int)
inf = x + y
ticked = x `f` y
qop = x Data.List.++ y
cons = x : y
left = (x +)
right = (+ x)
leftMinus = (x -)
cond = if x then y else z

cased = case x of
  Just a -> a
  b | b == b -> b
  _ -> x

lam = \x y -> x
lamCase = \case
  Just a -> a
  Nothing -> x
lamCases = \cases
  a b -> a
  c d -> d

multi = if | x -> x
            | y -> y

doBlock = do
  a <- x
  let b = a
  rec
    c <- x
    d <- c
  x

qualDo = Data.List.do
  a <- x
  a

letIn = let z = x in z
listed = [x, y]
arith = [1, 2 .. 10]
comp = [a + b | a <- x, let b = 1, b > 0, then group by a using x, then sortWith by a]
pair = (x, y)
sec1 = (x,)
sec2 = (, x)
unit = ()
pairCon = (,)
unboxed = (# x, y #)
ubUnit = (# #)
ubSum = (# x | #)
preUbT = (# , #)
preUbS = (# | #)
upd = x { field = y, other.nested = z, .. }
proj = x.field
sel = (.field)
sel2 = (.field.other)
parens = (x)
signed = x :: Int
label = #label
implicit = ?hole

decimal = 42
hashed = 1#
binary = 0b1010
octal = 0o755
hex = 0xFF
hexFloat = 0x1.2p3
float = 1.5
exponent = 1.5e-2
sci = 1e10
character = 'a'
escaped = '\n'
text = "hi"
escapeText = "a\nb"
gap = "hello\
\world"
