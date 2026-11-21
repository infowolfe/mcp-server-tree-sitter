# Pattern matching. Each in-clause is its own alternative, so names may repeat.

pinned = 1
name = [1, 2]

case name
in Integer => captured if pinned
  captured
in String | nil unless pinned
  name
in [head, *tail]
  head
in [*, mid, *]
  mid
in {key: value}
  value
in {key:}
  name
in {"key": 1}
  name
in (Integer)
  name
in (String | Integer)
  name
in 1..10
  name
in ^pinned
  pinned
in ^(pinned + 1)
  name
in Array[first, second]
  first
in Array(left, right)
  left
in Array[*, found, *]
  found
in Array(*, located, *)
  located
in Hash[label:]
  label
in Hash(title:)
  title
in {key:, **rest}
  rest
in {**nil}
  name
in Box::Inner
  name
in __LINE__
  name
in __FILE__
  name
in __ENCODING__
  name
else
  nil
end

name => [head, *tail]
name in [head, *tail]
