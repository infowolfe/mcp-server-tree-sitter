module Decls exposing (..)

greet : String -> String
greet name =
    name

destructure : ( Int, Int )
( a, b ) =
    ( a, b )

fromRecord : { name : String }
{ name, age } =
    name

fromList : List Int
[] =
    0

consBind : List Int
( x :: xs ) =
    x

asBind : Int
( n as m ) =
    n

unionBind : Maybe Int
Just n =
    n

ignored : Int
_ =
    1

applyAll _ p ( q, r ) Nothing () [ s ] { t } 'z' 0 "s" (Just q2) =
    p

infix left 0 (+) = add
infix right 5 (++) = Basics.append
infix non 4 (==) = eq

add x y =
    x

eq left right =
    left
