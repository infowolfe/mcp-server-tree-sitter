{-# LANGUAGE OverloadedStrings #-}

-- | Module header, export list, and import forms.
{-| A block haddock is not a plain comment. -}
-- A line comment stays a comment.
{- A block comment stays a comment. -}
-- ^ A caret haddock is still haddock.

#define FEATURE 1
#include <stdio.h>

module Corpus.Module
  ( greet
  , (+)
  , type Box
  , pattern Pat
  , Box(Con, type Fam, ..)
  , module Other.Mod
  ) where

import "containers" Data.Map
import qualified Data.List as L hiding (sort, type (:), pattern Empty, (+))
import Prelude

#if 0
greet = greet
#else
hidden
#endif

greet = 1
