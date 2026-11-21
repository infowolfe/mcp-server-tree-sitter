module Exprs exposing (..)

import Html as H
import Html.Attributes

unit =
    ()

tuple =
    ( 1, "a", 'b' )

listed =
    [ 1, 2, 3 ]

emptyList =
    []

record =
    { name = "ada", age = 1 }

updated =
    { record | name = "al", age = 2 }

emptyRecord =
    {}

fieldAccess =
    record.name

chained =
    record.name.length

parenAccess =
    (f x).name

recordAccess =
    { a = 1 }.a

accessCall =
    record.name 1

accessor =
    .name

accessorCall =
    .name record

parens =
    (1 + 2)

negated =
    -x

negatedParen =
    -(1 + 2)

called =
    greet "ada" 1

qualified =
    H.div

deepQualified =
    Html.Attributes.class

constructor =
    Just

constructed =
    Just 1

opFunc =
    (+) 1 2

opAlone =
    (|>)

opCons =
    (::) 1 []

plus = 1 + 2
minus = 1 - 2
times = 1 * 2
divide = 1 / 2
intDivide = 1 // 2
power = 1 ^ 2
equal = 1 == 2
notEqual = 1 /= 2
less = 1 < 2
greater = 1 > 2
lessEq = 1 <= 2
greaterEq = 1 >= 2
both = True && False
either = True || False
append = [] ++ []
applyLeft = f <| 1
applyRight = 1 |> f
composeLeft = f << g
composeRight = f >> g
consOp = 1 :: []
alt = a </> b
choiceOp = a <?> b
pipeDot = a |. b
pipeEq = a |= b

ifExpr =
    if True then 1 else 2

ifElse =
    if True then
        1
    else if False then
        2
    else
        3

lambda =
    \x y -> x

lambdaPats =
    \ (x :: xs) (a as b) { name } _ () [ y ] Nothing ( q, r ) -> x

caseExpr =
    case Just 1 of
        Just n ->
            n

        Nothing ->
            0

caseParen =
    (case 1 of
        1 ->
            2
    )

letExpr =
    let
        x = 1
        y = 2
    in
    x

letAnn =
    let
        z : Int
        z =
            1
    in
    z

letOneLine =
    let x = 1 in x

shader =
    [glsl|
precision mediump float;
void main() {
    gl_FragColor = vec4(1.0);
}
|]
