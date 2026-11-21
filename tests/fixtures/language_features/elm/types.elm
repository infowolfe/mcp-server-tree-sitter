module Types exposing (..)

type Color
    = Red
    | Green
    | Blue

type Maybe a
    = Just a
    | Nothing

type Result err ok
    = Ok ok
    | Err err

type Widget a
    = Widget { label : String, value : a }
    | -- variant comment
      Tagged String Int
    | Other ( String, Int )

type alias Unit =
    ()

type alias Empty =
    {}

type alias Pair a b =
    ( a, b, String )

type alias Rec a =
    { a | name : String, age : Int, nested : { x : Float } }

type alias Arrow a b =
    (a -> b) -> List a -> Html.Html msg -> ()

annotated : (a -> b) -> { r | name : String, age : Int } -> ( Int, String ) -> List a -> Html.Html msg -> ()
annotated _ _ _ _ _ =
    ()
