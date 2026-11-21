local plain
local left, right
local frozen <const> = 1
local closer <close>
local marked <const>, tagged <close> = 2, nil
local assigned, other = 3, 4
local only_attr <const>, bare = 5, 6
local pkg = {mod = {}}
local obj = {field = {}}

local function greet(name, extra, ...)
  if extra == nil then
    return
  end
  if name == nil then
    return;
  end
  return name, extra, ...
end

function greet_global(name)
  return name
end

function pkg.mod.item()
  return frozen
end

function obj:method(name)
  return name
end

function obj.field:method(name)
  return name
end

local anon = function(name)
  return name
end

local vararg_only = function(...)
  return ...
end

local empty = function()
end

return greet(plain, left, right, assigned, other, only_attr, bare, closer, marked, tagged, anon, vararg_only, empty)
