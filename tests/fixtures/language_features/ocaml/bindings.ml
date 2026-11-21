let id x = x

let labeled ~name ?optional ~rename:inner ?opt_rename:inner2 = name

let defaults ?(count = 1) ~named:(bound = 1) = count + bound

let locals ~(local_ local_name) (local_ also_local) ~place:(local_ placed) = local_name

let polymorphic (type a) (type b : value) (type (c : value) (d : value))
    (visitor : 'a. 'a -> 'a) (item : int @ local) =
  visitor item

let coerced x :> int = x

let rec even n = odd n
and odd n = even n

let mutable cell = 0

let (+) left right = left

let annotated : 'a. 'a -> 'a = fun x -> x

let abstract : type a. a -> a = fun x -> x

let moded @ local = cell

let nested =
  let open Container in
  let module Local = struct
    let value = 1
  end in
  let exception Boom of int in
  let type inline = int in
  Local.value
