let collections seed items =
  let pair = seed, items in
  let labeled = ~name:seed, items in
  let punned = ~name, items in
  let typed_label = ~(name : int), items in
  let unboxed = #(seed, ~name:items) in
  let consed = seed :: items in
  let listed = [seed; items] in
  let arrayed = [|seed; items|] in
  let empty_array = [||] in
  let iarray = [:seed; items:] in
  let empty_iarray = [::] in
  let guarded = [seed when ready] in
  let ranged = [|seed for index = 1 to 3 when seed|] in
  let descending = [:seed for index = 3 downto 1 and item in items:] in
  let walked = [seed for item in items when seed] in
  let record =
    {
      field = seed;
      Container.other : int = seed;
      pun;
    }
  in
  let updated = { record with field = seed } in
  let unboxed_record = #{ field = seed; other } in
  let called = callee ~name ~name:seed ?optional ?(optional : int) seed in
  let object_value =
    object (self)
      method greet = self
    end
  in
  ( pair,
    labeled,
    punned,
    typed_label,
    unboxed,
    consed,
    listed,
    arrayed,
    empty_array,
    iarray,
    empty_iarray,
    guarded,
    ranged,
    descending,
    walked,
    record,
    updated,
    unboxed_record,
    called,
    object_value )
