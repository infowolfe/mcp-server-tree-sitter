module Corpus.Data where

data D a
  = forall x. Show x => Prefix !a ~x
  | a :&: a
  | Record { field, other :: !Int, lazy :: ~a }
  | ()
  | (# #)
  | []
  | (Int, Bool)
  | (# Int, Bool #)
  | (# Int | #)
  deriving stock (Eq, Show)
  deriving anyclass Collect
  deriving newtype Num
  deriving Eq via Int

newtype N a = N a
newtype R a = R { getR :: a }

data G a where
  G1 :: Int -> G Int
  G2, G3 :: forall a. Show a => { fld :: a } -> G a

data family DF a :: *
data instance DF Int = DFInt Int
newtype instance DF Bool = DFBool { getBool :: Int }

type family F a :: * where
  F Int = Bool
  F a = a

type family Inj a = r | r -> a where
  Inj Int = Bool

-- hs-boot abstract family. The layout is only `..`.
type family Abstract a where
  ..
