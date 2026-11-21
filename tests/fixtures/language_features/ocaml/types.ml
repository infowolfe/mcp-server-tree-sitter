type color =
  | Red
  | Green of int
  | Blue of { shade : int }

type 'a box = Box of 'a

type private_int = private int

type point = { mutable x : int; y : int }

type synonym = color = Red | Green of int

type open_color = ..

type open_color += Extra of string

type foreign = external "C_color"

type foreign_quoted = external {|C_color|}

type 'a constrained = 'a list constraint 'a = int

type (+'a, -'b, !'c) variance = 'a * 'b * 'c

type gadt =
  | Pack : 'a. 'a -> gadt
  | Kinded : (_ : value) . int -> gadt
  | Recorded : { code : int } -> gadt

type gadt_simple = Pack : int -> gadt_simple

type alias = int as 'a

type pair = int * string

type labeled_pair = name:string * age:int

type unboxed_tuple = #(int * float# * name:string)

type unboxed_record = #{ re : float#; im : string }

type obj = < greet : string -> string; count : int; .. >

type bare_obj = < >

type open_obj = < .. >

type poly_method = < id : 'a. 'a -> 'a >

type hash_ty = #greeter

type hash_applied = int #greeter

type hash_multi = (int, string) #pair_class

type poly = [ `A of int & string | `B ]

type poly_open = [> `A | `B ]

type poly_closed = [< `A | `B > `A ]

type pkg = (module Public)

type pkg_named = (module M : Public)

type local_fn =
  local_ (int * int) -> name:local_ int -> local_ ('a . int) -> local_ int

type arrow = int -> string

type optional_arrow = ?name:string -> int -> int

type poly_arrow = ('a. 'a -> 'a) -> int

type abstract_arrow = (type a. a -> a) -> int

type any = _

type parenthesized = (int)

type kind_var = ('a : value)

type constructed = (int, 'a : value) result

type local_open = Stdlib.(int)

type local_poly = Stdlib.([ `A of int ])

type local_pkg = Stdlib.((module Public))

type local_unboxed = Stdlib.(#(int * int))

type local_kind = Stdlib.(('a : value))

type applied_path = Make(Arg).t

type ('a : value, 'b : value) kinded : value = Leaf : (_ : value) . kinded

type global_record = { global_ raw : int @@ local }

type global_variant =
  | A of global_ int @@ local * string @@ portable
  | B of { inner : int @@ local }

type poly_field = { apply : 'a. 'a -> 'a }

type destroyed := int

type nonrec color = int

exception Boom of int

exception Alias = Stdlib.Failure

exception Recorded of { code : int }

exception Cons = (::)
