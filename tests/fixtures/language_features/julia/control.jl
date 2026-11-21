# Control flow, scope, exceptions, and open tuples.

const THRESHOLD = 1
GLOBAL_VAR = 0

function classify(n::Int)
    if n < 0
        return "neg"
    elseif n == 0
        return "zero"
    else
        return "pos"
    end
end

function loop_controls()
    total = 0
    for i in 1:4
        if i == 2
            continue
        end
        if i == 4
            break
        end
        total += i
    end
    return total
end

function for_forms()
    s = 0
    for i = 1:2, j ∈ 1:2
        s += i + j
    end
    for (a, b) in [(1, 2), (3, 4)]
        s += a + b
    end
    return s
end

function use_outer()
    x = 0
    for outer x in 1:2
        x
    end
    return x
end

function while_loop()
    n = 0
    while n < THRESHOLD
        n += 1
    end
    return n
end

function scopes()
    local x = 1
    global GLOBAL_VAR = 3
    return x + GLOBAL_VAR
end

function try_all()
    try
        1
    catch err
        err
    else
        2
    finally
        3
    end
end

function try_catch()
    try
        error("boom")
    catch err
        err isa ErrorException
    end
end

function try_bare()
    try
        error("boom")
    catch
        false
    end
end

function try_finally()
    try
        1
    finally
        2
    end
end

function pair_of()
    return 1, 2
end

function nothing_back()
    return
end

classify(1)
classify(0)
classify(-1)
loop_controls()
for_forms()
use_outer()
while_loop()
scopes()
try_all()
try_catch()
try_bare()
try_finally()
pair_of()
nothing_back()

let x = 1, y = 2
    x + y
end

let
    z = 1
    z
end

begin
    a = 1
    a + 1
end

sym = :inside
quote
    $sym
    $(THRESHOLD + 1)
end

1, 2
left, right = 1, 2
