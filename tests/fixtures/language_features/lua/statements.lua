local ready = true
local count = 0
local items = {10, 20}
local obj = {field = {7}}

-- empty statement
;

ready, count, obj.field[1] = false, 1, 2

::start::
if count > 1 then
  goto finish
end
count = count + 1
goto start
::finish::

do
  local inner = count
  inner = inner + 1
end

-- optional body omitted
do
end

while ready do
  break
end

while false do
end

repeat
  count = count + 1
until count > 0

repeat
until false

if ready then
  count = 1
elseif count == 0 then
  count = 2
elseif count < 0 then
  count = 3
else
  count = 4
end

if false then
elseif false then
else
end

if false then
  count = 0
else
  count = 1
end

for i = 1, 10, 2 do
  count = i
end

for i = 1, 3 do
  count = i
end

for _ = 1, 1 do
end

for key, _ in pairs(items) do
  count = key
end

for value in ipairs(items) do
  count = value
  break
end

do
  return 1, 2;
end

return count
