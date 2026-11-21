let bang = (!)
let bangbang = (!!)
let tilde = (~+)
let query = (?+)
let plus = (+)
let minus = (-)
let dot_plus = (+.)
let star = ( * )
let slash = ( / )
let percent = ( % )
let star_dot = ( *. )
let pow = ( ** )
let pow_dot = ( **. )
let shift = (lsl)
let logical_shift = (lsr)
let arith_shift = (asr)
let modulo = (mod)
let land_op = (land)
let lor_op = (lor)
let lxor_op = (lxor)
let at = (@)
let caret = (^)
let at_gt = (@>)
let eq = ( = )
let gt = ( > )
let lt = ( < )
let ne = ( <> )
let neq = ( != )
let dollar = ( $ )
let amp = ( & )
let ampamp = ( && )
let bar = ( || )
let word_or = (or)
let pipe = ( |> )
let assign = (:=)
let hash = (##)
let hash_plus = (#+)
let let_op = (let+)
let and_op = (and+)
let match_op = (match+)
let idx = (.!())
let idx_dots = (.!(;..))
let idx_str = (.![;..])
let idx_big = (.!{;..})
let idx_set = (.!()<-)
let cons = (::)

let apply_ops x y arr s ba r =
  let summed = x + y in
  let differ = x - y in
  let dotted = x +. y in
  let product = x * y in
  let ratio = x / y in
  let remainder = x % y in
  let scaled = x *. y in
  let shifted = x lsl y in
  let shifted_right = x lsr y in
  let shifted_arith = x asr y in
  let wrapped = x mod y in
  let bits = x land y in
  let either = x lor y in
  let flipped = x lxor y in
  let raised = x ** y in
  let raised_dot = x **. y in
  let joined = x @ y in
  let concatenated = x ^ y in
  let same = x = y in
  let above = x > y in
  let below = x < y in
  let different = x <> y in
  let unequal = x != y in
  let sent = x $ y in
  let both = x & y in
  let both_lazy = x && y in
  let either_word = x or y in
  let either_lazy = x || y in
  let piped = x |> y in
  let stored = x := y in
  let hashed = x ## y in
  let hashed_plus = x #+ y in
  let forced = !x in
  let forced_twice = !!x in
  let tilted = ~+x in
  let queried = ?+x in
  let unary = ~-x in
  let signed = +x in
  let negated = -x in
  let positive_float = +.x in
  let negative_float = -.x in
  let cell = arr.(0) in
  let custom = arr.!(1) in
  let qualified = arr.Container.!(2; 3) in
  let byte = s.[0] in
  let custom_byte = s.![1] in
  let block = ba.{0, 1} in
  let custom_block = ba.!{0} in
  let member = r.field in
  let unboxed_member = r.#field in
  let foreign = r.Container.field in
  let indexed = (.field.idx_mut(0).#other) in
  let updated_name = name <- y in
  let updated_field = r.field <- y in
  let updated_cell = arr.(0) <- y in
  let updated_byte = s.[0] <- y in
  let updated_block = ba.{0} <- y in
  let _ = summed + differ + int_of_float dotted in
  ( product,
    ratio,
    remainder,
    scaled,
    shifted,
    shifted_right,
    shifted_arith,
    wrapped,
    bits,
    either,
    flipped,
    raised,
    raised_dot,
    joined,
    concatenated,
    same,
    above,
    below,
    different,
    unequal,
    sent,
    both,
    both_lazy,
    either_word,
    either_lazy,
    piped,
    stored,
    hashed,
    hashed_plus,
    forced,
    forced_twice,
    tilted,
    queried,
    unary,
    signed,
    negated,
    positive_float,
    negative_float,
    cell,
    custom,
    qualified,
    byte,
    custom_byte,
    block,
    custom_block,
    member,
    unboxed_member,
    foreign,
    indexed,
    updated_name,
    updated_field,
    updated_cell,
    updated_byte,
    updated_block )
