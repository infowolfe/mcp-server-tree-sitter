module Corpus.Classes where

class (Eq a) => Collect a b | a -> b, b -> a where
  collect :: a -> b
  default collect :: a -> b
  type Elem a = r | r -> a
  type Elem a :: *
  data family Store a

instance forall a. Eq a => Collect [a] a where
  collect xs = xs
  type Elem [a] = a
  data instance Store [a] = StoreList [a]

deriving stock instance Eq a => Eq (Box a)
deriving via Int instance Eq (Box Int)

default (Int, Double)
default ()
