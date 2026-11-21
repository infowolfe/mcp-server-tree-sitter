module Greeting = struct
  let greet name = name
end

module rec Left : sig
  val ping : int
end = struct
  let ping = 1
end
and Right : sig
  val pong : int
end = struct
  let pong = 2
end

module Make (Config : sig
  val n : int
end)
(Extra : sig end @ local) : sig
  val n : int
end @ local =
struct
  let n = 1
end

module Alias := Greeting.Nested

module Applied_path := Make(Greeting)

module Wrapped = (Greeting : sig
  val greet : string -> string
end)

module Moded = (Greeting @ local)

module Ascribed = (Greeting : sig end @ local)

module Paren = (Greeting)

module From_struct = (struct
  let n = 1
end)

module Packed = (val marker : sig
  val marker : int
end :> sig end)

module Applied = Make(struct
  let n = 1
end) (struct end)

module Empty_apply = Make()

module Generated =
  functor (Item : sig
    val n : int
  end)
  ->
  struct
    let n = 1
  end

module Generated_empty = functor () -> struct
  let n = 0
end

open Greeting
open! Greeting
open struct
  let local_value = 1
end

include Greeting
include functor Make
include struct
  let included = 1
end
[@@include_attr]
include Greeting @@ local

module type Public = sig
  @@ local portable
  open! Greeting.Nested
  open Greeting
  include functor Public
  include sig
    val greet : string -> string
  end
  [@@include_sig]
  @@ local
  val greet : string -> string @@ local [@@val_attr]
  val%local identity : 'a. 'a -> 'a
  external raw : int -> int @@ local = "raw" {|raw_quoted|} [@@raw_attr]
  module rec (Inner @@ local) : sig end @@ local
  type carrier =
    | A of int @@ local * string @@ portable
    | B of { slot : int @@ local }
end

module type Strong = Public with Greeting.Nested

module type Eqs =
  Public
  with type t = int
   and type 'a u = 'a list constraint 'a = int
   and type v := int
   and type w = private int
   and module M = Greeting.Nested
   and module N := Greeting.Nested
   and module type T = Public
   and module type U := Public
   and kind_ layout = value
   and kind_ other := _

module type Of_mod = module type of Greeting

module type Of_struct = module type of struct
  let n = 1
end

module type Arrow = sig end -> sig end

module type Arrow_mode = sig end @ local -> sig end @ portable

module type Functor_sig = functor (X : sig end) -> sig end

module type Paren_sig = (sig
  val n : int
end)

module type Replaced := Public

module (Positioned @ local) (Param : sig end @ local) : sig end @ local =
  Greeting
