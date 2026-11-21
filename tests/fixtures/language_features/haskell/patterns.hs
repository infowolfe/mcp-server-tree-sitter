module Corpus.Patterns where

pattern Pat x = Just x
pattern Bi x <- Just x where
  Bi x = Just x
pattern Sig :: Int -> Maybe Int
pattern P, Q :: Int -> Maybe Int

f (view -> x) = x
g x@(Just y) = y
h !z = z
i ~w = w
j (Point { x = a, y, .. }) = a
k (-1) = 1
m (-1.5) = 1
n (a, b) = a
o [a, b] = a
p (# a, b #) = a
q (# a | #) = a
r (Con @Int x) = x
s (Con (type Int) x) = x
