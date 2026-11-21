module Corpus.Types where

type Syn a b = (a, b)
type a +++ b = (a, b)
type Head @k (a :: *) _ = a
type K a :: *
type role Box representational nominal phantom _
type Id = forall a. a -> a
type Vis = forall a -> a -> a
type Lin = Int %1 -> Int
type LinArrow = Int ->. Int
type Imp = ?hole :: Int
type Nested = Eq a => a -> a
type Star = *
type Wild = _
type Prom = 'Just
type PromList = '[]
type PromUnit = '()
type PromTuple = '(Int, Bool)
type PromPrefix = '(,)
type ListTy = [Int]
type TupleTy = (Int, Bool)
type UbTy = (# Int, Bool #)
type UbSum = (# Int | Bool #)
type PList = []
type PTuple = (,)
type PUbT = (# , #)
type PUbS = (# | #)
type UnitTy = ()
type UbUnit = (# #)
type App = Maybe Int
type KindApp = Proxy @Int
type Qual = Data.Maybe.Maybe
type ParenKind = (Int :: *)
type Inferred = forall {a} b. a -> b
type Ctr = (Eq a :: *) => a
type ForallCtr = (forall a. Eq a) => a
