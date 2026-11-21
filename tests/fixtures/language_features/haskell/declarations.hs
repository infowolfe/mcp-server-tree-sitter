module Corpus.Declarations where

f, g :: Int
f x y = x
(h) z = z
a <> b = a
(p, q) = p
u : v = u
?hole = 1

guarded x
  | x > 0 = x
  | otherwise = x
  where
    extra = x

matched x | Just y <- x = y
matched x | Just y <- x, let z = y, z > 0 = z

infixl 5 +, `f`
infixr 9 .
infix ==

-- GHC.Types spells the function arrow's fixity this way. The grammar keeps the production.
infixr -1 ->
