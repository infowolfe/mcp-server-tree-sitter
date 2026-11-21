class type ['a] greeter_type =
  object ('a)
    inherit parent_type
    val mutable count : int
    val virtual hidden : int
    method greet : string -> string
    method private secret : int
    method virtual describe : string
    method id : 'a. 'a -> 'a
    constraint 'a = int
  end

class type virtual ['a, 'b] pair_type = object end

class type opened_type = let open Container in object end

class type aliased = Container.other_type

class type instantiated_type = [int, string] pair_type

class functional : int -> object
  method get : int
end =
  object
    method get = 1
  end

class virtual ['a] holder (seed : int) : object
  method get : int
end =
  object
    val mutable count = seed
    val! mutable flag = true
    val virtual hidden : int
    method get = count
    method private secret = count
    method! get = count
    method virtual describe : string
    method coerced x :> int = x
    inherit parent as super
    inherit! other
    initializer count
    constraint 'a = int
    [@@@class_warn]
    [%%class_ext]
  end

class maker =
  fun (seed : int) ->
    object
      method get = seed
    end

class applied = base ~label 1

class typed =
  (object
     method get = 1
   end : greeter_type)

class wrapped = (object end)

class opened = let open Container in object end

class bound =
  let seed = 1 in
  object
    method get = seed
  end

class instantiated = [int, string] holder

class ['a] and_left = object end

and and_right = object end

let sample other =
  let built = new holder in
  let qualified = new Container.holder in
  let copied = {< count = 1; hidden >} in
  let empty_copy = {< >} in
  let called = other#greet in
  built, qualified, copied, empty_copy, called
