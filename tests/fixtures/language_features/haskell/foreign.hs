module Corpus.Foreign where

foreign import ccall safe "greet" c_greet :: Int -> Int
foreign import ccall unsafe "unsafe_greet" c_unsafe :: Int -> Int
foreign import capi interruptible "header.h value" c_value :: Int
foreign import stdcall "std" c_std :: Int -> Int
foreign import prim "prim" c_prim :: Int
foreign import javascript "js" c_js :: Int
foreign import MONAD "custom" c_custom :: Int
foreign export ccall "greet" greet :: Int -> Int
foreign export ccall greet :: Int -> Int

greet :: Int -> Int
greet name = name
