kind_ layout = layout

kind_ qualified = Container.layout

kind_ applied = Make(Arg).layout

kind_ product = layout & immediate

kind_ bounded = layout mod local portable

kind_ with_type = layout with int

kind_ with_modality = layout with int @@ local

kind_ axes = layout imm global

kind_ paren_axes = (layout & immediate) imm

kind_ of_type = kind_of_ int

kind_ any = _

kind_ wrapped = (layout)

kind_ bare

type carrier : layout = int

type ('a : layout, 'b : immediate) box : layout = Leaf

let mutable cell = 0

let positioned @ local portable = cell

let (named @ local) = cell

let typed_mode : int @ local = cell

let poly_mode : 'a. 'a -> 'a @ local = fun x -> x

let many (type t : layout) (item @ local) = item

let f ~(local_ x) ~label:(local_ y) (local_ z) = local_ (x, y, z)

module Make_mode (Param : sig end @ local) @ local = Container

module (Bound @ local) (Param : sig end @ local) : sig end @ local = Container

module Moved = (Container @ local)

module Ascribed_mode = (Container : sig end @ local)

let use_modes value =
  let stacked = stack_ value in
  let stacked_app = stack_ Cons value in
  let borrowed = borrow_ value in
  let localized = local_ value in
  let escaped = exclave_ value; value in
  let indexed = (.field.idx_mut(0).#slot) in
  let listed = [value for item = 1 to 3 and other in value when value] in
  let arrayed = [|value for item = 3 downto 1|] in
  let iarray = [:value for item in value when value:] in
  let unboxed = #(value, ~name:value) in
  let record = #{ slot = #1.0; name = value } in
  let read = value.#slot in
  ( stacked,
    stacked_app,
    borrowed,
    localized,
    escaped,
    indexed,
    listed,
    arrayed,
    iarray,
    unboxed,
    record,
    read )
