module Patterns exposing (..)

match value =
    case value of
        _ ->
            0

        name ->
            1

        ( a, b, c ) ->
            a

        () ->
            2

        [] ->
            3

        [ x, y ] ->
            x

        [ z :: zs ] ->
            z

        { name, age } ->
            name

        Just n ->
            n

        Nothing ->
            4

        Ok (Just inner) ->
            inner

        Node Nothing ->
            5

        Pair ( a, b ) ->
            a

        Wrap () ->
            6

        Items [ item ] ->
            item

        Rec { field } ->
            field

        Lit 'a' ->
            7

        Num 1 ->
            8

        Str "s" ->
            9

        Escaped '\n' ->
            10

        name as bound ->
            bound

        (Just n as wrapped) ->
            wrapped

        x :: xs :: rest ->
            x

        Foo.Bar.Baz q ->
            q

matchCall ctor arg =
    ctor arg
