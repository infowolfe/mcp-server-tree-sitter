# Statement forms. break/next/redo stay inside a loop; retry stays inside rescue.

flag = true
other = false
name = 1
items = [1, 2, 3]

name = 1 if flag
name = 1 unless other
name = 1 while false
name = 1 until true
fallback = missing rescue nil

if flag then
  name
elsif other then
  other
else
  nil
end

unless flag then
  nil
else
  name
end

while false do
  break
  next
  redo
end

until true do
  name
end

for name in items do
  name
end

for head, *rest in items do
  head
end

case name
when 1, 2 then
  name
else
  nil
end

begin
  name
rescue StandardError, *items => ex
  retry
else
  name
ensure
  name
end

BEGIN {
  started = 1
}

END {
  started = 0
}
