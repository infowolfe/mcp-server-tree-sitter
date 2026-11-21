let left = 1
let right = 2
let flag = true
let sum = left + right
let difference = left - right
let product = left * right
let quotient = left / right
let remainder = left % right
let bits = left & right
let either = left | right
let flipped = left ^ right
let shifted = left << 1
let shiftedRight = left >> 1
let less = left < right
let greater = left > right
let lessOrEqual = left <= right
let greaterOrEqual = left >= right
let same = left == right
let different = left != right
let identical = left === right
let notIdentical = left !== right
let both = flag && flag
let eitherFlag = flag || flag
let coalesced = left ?? right
let checked = left is Int
let cast = left as Int
let castOptional = left as? Int
let castForced = left as! Int
let halfOpen = left..<right
let closed = left...right
let tail = left...
let prefixRange = ...right
let prefixHalf = ..<right
let negated = -left
let positive = +left
let inverted = !flag
let complement = ~left
let forced = left!
let piped = left |> right
let bumped = +++ left
let described = left.description
let indexed = (left, right).0
let chosen = flag ? left : right
let chosenNil = flag ? nil : left
let row = (left: left, right: right)
let items = [left, right, left]
let table = ["a": left, "b": right]
let emptyTable: [String: Int] = [:]
let implicit = .success
let referred = Base.greet(name:)
let referredPair = Base.combine(left:right:)
let macroValue = #stringify(left)
let isolation = #isolation
let keyPath = \Base.hidden
let keyPathString = #keyPath(Base.hidden)
let selector = #selector(Base.greet)
let getterSelector = #selector(getter: Base.hidden)
let setterSelector = #selector(setter: Base.hidden)
let keywordName = `class`

func greet(name: Int) -> Int {
    name
}

func combine(left: Int, right: Int) -> Int {
    left
}

func mutate(_ value: inout Int) {
    value += 1
}

func load() throws -> Int {
    0
}

func loadAsync() async throws -> Int {
    0
}

class Owner {
    func run(other: Int) {
        let closure = { [weak self, unowned(unsafe) other = other] (label name: Int) async throws -> Int in
            name
        }
        let typed = { (name: Int) -> Int in
            name
        }
        let forcedReturn = { () -> Int! in
            0
        }
        let short = { name in
            name
        }
        let mapped = items.map { $0 }
        _ = closure
        _ = typed
        _ = forcedReturn
        _ = short
        _ = mapped
        _ = self
    }
}

struct Builder {
    init(body: () -> Int) {}
}

let built = Builder {
    1
}

struct Box {
    var values: [Int]
    var child: Box?
}

let nestedPath = \Box.values[0]?.self!
let childPath = \Box.child?.values

func useEffects() async throws {
    let loaded = try load()
    let maybe = try? load()
    let forcedLoad = try! load()
    let awaited = await loadAsync()
    var box = 1
    let consumed = consume box
    let copied = copy box
    let unsafeValue = unsafe box
    let composed = try await unsafe loadAsync()
    let reversed = unsafe try load()
    var number = 1
    mutate(&number)
    let called = greet(name: left)
    let labeled = combine(left: left, right: right)
    let trailed = greet(name: left) { value in
        value
    }
    let element = items[left]
    _ = loaded
    _ = maybe
    _ = forcedLoad
    _ = awaited
    _ = consumed
    _ = copied
    _ = unsafeValue
    _ = composed
    _ = reversed
    _ = called
    _ = labeled
    _ = trailed
    _ = element
}
