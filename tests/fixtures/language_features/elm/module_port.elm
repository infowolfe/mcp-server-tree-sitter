port module Ports.Outbound exposing (..)

port send : String -> Cmd msg

port receive : (String -> msg) -> Sub msg
