let control ready value fallback xs =
  let branched =
    if ready; ready then value else fallback
  in
  let one_arm = if ready then value in
  let looped =
    while ready; ready do
      value;
      fallback
    done
  in
  let empty_loop = while ready do done in
  let counted =
    for index = 1 to 3 do
      value
    done
  in
  let counted_down =
    for (first, _second) = 3 downto 1 do
      first
    done
  in
  let empty_for = for index = 1 to 1 do done in
  let matched =
    match value with
    | found when ready -> found
    | _ -> .
  in
  let matched_op = match+ value with found -> found in
  let selected =
    function
    | 0 -> value
    | _ -> fallback
  in
  let identity = fun item -> item in
  let labeled = fun ?(count = 1) ~name -> count, name in
  let typed_fun = fun item : int -> item in
  let moded_fun = fun item @ local -> item in
  let attempted =
    try value with
    | missing -> missing
  in
  let checked = assert value in
  let deferred = lazy value in
  let opened = Container.(value) in
  let opened_list = Container.[value; fallback] in
  let opened_array = Container.[|value|] in
  let opened_iarray = Container.[:value:] in
  let opened_record = Container.{ field = value } in
  let packaged = (module Container : sig end) in
  let built = new greeter in
  let copied = {< count = 1; hidden >} in
  let invoked = value#greet in
  let grouped = begin
    value;
    [@between] fallback
  end in
  let ascribed = (value : int :> string) in
  let coerced = (value :> int) in
  let moded = (value : int @ local) in
  let mode_only = (value : @ local) in
  let stacked = stack_ value in
  let stacked_fn = stack_ function item -> item in
  let borrowed = borrow_ value in
  let localized = local_ value; fallback in
  let escaped = exclave_ value; fallback in
  let yacc = $2 in
  ( branched,
    one_arm,
    looped,
    empty_loop,
    counted,
    counted_down,
    empty_for,
    matched,
    matched_op,
    selected,
    identity,
    labeled,
    typed_fun,
    moded_fun,
    attempted,
    checked,
    deferred,
    opened,
    opened_list,
    opened_array,
    opened_iarray,
    opened_record,
    packaged,
    built,
    copied,
    invoked,
    grouped,
    ascribed,
    coerced,
    moded,
    mode_only,
    stacked,
    stacked_fn,
    borrowed,
    localized,
    escaped,
    yacc,
    xs )
