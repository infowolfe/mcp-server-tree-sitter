let (~name:person, age) = ("Ada", 1)
let (~label, extra) = (1, 2)
let (~(typed : int), rest) = (1, 2)

let classify value =
  match value with
  | 0 | 1 as small -> small
  | (found : int) -> found
  | lazy deferred -> deferred
  | exception Exit -> 0
  | effect Stop, continue -> continue
  | effect Stop payload, continue -> continue
  | x :: xs -> x
  | [head; tail] -> head
  | [|cell|] -> cell
  | [:cell:] -> cell
  | { field = inner; bare; Container.qualified : int = marked; _ } -> inner
  | #{ re = real; im } -> real
  | #(left, ~name:right) -> left
  | x, .. -> x
  | ~name:labeled, other -> labeled
  | Container.[item] -> item
  | Container.(packed) -> packed
  | Container.[:cell:] -> cell
  | (module Name : Sig) -> 0
  | #color -> 0
  | `Tag payload -> payload
  | `Bare -> 0
  | Some (type a) payload -> payload
  | M.Point (x, y) -> x
  | () -> 0
  | true -> 1
  | false -> 0
  | [] -> 0
  | 'a' .. 'z' -> 0
  | -2 .. +4 -> 0
  | 1 .. 9 -> 0
  | -1 -> 0
  | +2 -> 0
  | (grouped) -> grouped
  | _ -> 0

let range_param (1 .. 3) = ()
let operator_name (+) = (+)
