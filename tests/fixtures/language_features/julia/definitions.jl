# Modules, imports, types, functions, and macros.

module Parent
    module A
        const value = 1
    end

    module B
        import ..A: value as a_value
        import ..A
        const seen = a_value + A.value
    end

    using .A: value
    const parent_value = value
end

module Surface
    export greet
    public extra

    greet(name = "world") = name
    extra = 1
end

module Macros
    macro twice(ex)
        esc(ex)
    end
end

baremodule Bare
end

import Base as B
using Base: sin as sine
using Base: cos
import Base: tan as tangent
import Base.Math
using Base.Math: log

abstract type Animal end
abstract type Container{T} end

struct Dog <: Animal
    name::String
end

mutable struct Box{T}
    value::T
end

struct Pair
    a::Int
    b::Int
    Pair(x::Int) = new(x, x)
end

primitive type Word 32 end

const Vec = Vector{T} where T

function greet(name = "world")
    return name
end

function only_int(::Int)
    return 1
end

function idfn(x::T) where {T}
    return x
end

function id2(x::T) where T
    return x
end

function bounded(x::T) where {T<:Integer}
    return x
end

function show_splat(a, rest...)
    return a, rest
end

function ints(xs::Int...)
    return xs
end

function undefined_fn end

identity_fn = function (x)
    return x
end

short(x::T) where {T} = x

macro m(args...)
    return 1
end

modname = :Generated
quoted_module = quote
    module $modname
    end
end

dog = Dog("rex")
dog.name
box = Box(1)
box.value = 2
Pair(1)
greet()
greet(name = "julia")
only_int(1)
idfn(1)
id2("a")
bounded(1)
show_splat(1, 2, 3)
ints(1, 2)
identity_fn(1)
short(1)
B.sin(0)
sine(0)
cos(0)
tangent(0)
Math.sin(0)
log(1)
Surface.greet()
Surface.extra
Macros.@twice 1 + 1
@m 1 2
@m(1, 2)
@m[1, 2]
@m{1, 2}
@. 1 + 2
