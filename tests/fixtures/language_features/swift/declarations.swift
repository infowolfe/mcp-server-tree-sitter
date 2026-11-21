public typealias Pair = (name: Int, other: String)
public typealias BorrowingCallback = (borrowing String) -> Void
public typealias Callback = (Int) async throws -> Bool
public typealias TypedThrow = (Int) throws(LoadError) -> Bool
public typealias OptionalInt = Int?
public typealias DoubleOptional = Int??
public typealias Numbers = [Int]
public typealias Table = [String: Int]
public typealias Meta = Int?.Type
public typealias PairMeta = (Int, String).Type
public typealias Bracket = [Int].Index
public typealias DictBracket = [String: Int].Values
public typealias OpaqueAlias = some Equatable
public typealias ExistentialAlias = any Equatable
public typealias Composition = Equatable & Hashable
public typealias Suppressed = ~Copyable
public typealias ParenthesizedSome = (some Equatable)
public typealias ParenthesizedAny = (any Equatable)
public typealias SendableFn = @Sendable (Int) -> Void
public typealias List = Array<Int>

precedencegroup PipePrecedence {
    higherThan: AdditionPrecedence
    lowerThan: MultiplicationPrecedence
    associativity: left
    assignment: true
}

infix operator |>: PipePrecedence
prefix operator +++
postfix operator ***

prefix func +++ (value: Int) -> Int {
    value
}

postfix func *** (value: Int) -> Int {
    value
}

infix func |> (lhs: Int, rhs: Int) -> Int {
    lhs
}

public protocol Container: Equatable {
    associatedtype Item: Equatable = Int
    associatedtype UnsafeItem: @unchecked Sendable
    var ink: Int { get set }
    func draw()
    init()
    subscript(index: Int) -> Int { get }
}

@objc public protocol ObjCProto {
    @objc optional func ping()
}

open class Base {
    public private(set) var hidden: Int = 0
    public var storage: Int = 0
    public required init() {}
    public init?(value: Int) {
        self.init()
    }
    public init!(raw: Int) {
        self.init()
    }
    deinit {
        discard self
    }
    open func greet(name: Int) -> Int {
        name
    }
    public class func factory() -> Self {
        self.init()
    }
    public func load() -> Int! {
        0
    }
}

public class Child: Base {
    public override required init() {
        super.init()
    }
    public convenience init(value: Int) {
        self.init()
    }
    lazy var cached: Int = 0
    weak var parent: Base?
    unowned var owner: Base
    unowned(safe) var safeOwner: Base
    unowned(unsafe) var rawOwner: Base
    public init(owner: Base, safeOwner: Base, rawOwner: Base) {
        self.owner = owner
        self.safeOwner = safeOwner
        self.rawOwner = rawOwner
        super.init()
    }
    public override func greet(name: Int) -> Int {
        super.greet(name: name)
    }
    public static func shared() -> Int {
        0
    }
    public dynamic func objcDynamic() {}
    nonisolated func detached() {}
    nonisolated(nonsending) func hop() {}
    nonisolated(unsafe) var cache: Int = 0
    public var computed: Int {
        get async throws {
            0
        }
        set(newValue) {}
        _modify {
            yield &storage
        }
    }
    public var stored: Int = 0 {
        willSet(upcoming) {}
        didSet(previous) {}
    }
    public subscript(index: Int) -> Int {
        get {
            index
        }
        set {}
    }
    public func apply(
        _ value: inout Int,
        callback: @escaping () -> Void,
        lazyValue: @autoclosure () -> Int,
        borrowed: borrowing String,
        consumed: consuming String,
        sent: sending String,
        actorValue: isolated String
    ) -> Int {
        callback()
        return lazyValue()
    }
    public func defaults(name: Int = 0) -> Int {
        name
    }
}

public actor Mailbox {
    public func send() {}
}

distributed actor Remote {
    distributed func call() {}
}

public struct Point: Equatable & Hashable {
    public var x: Int
    public init(x: Int) {
        self.x = x
    }
    public mutating func update() {}
    public nonmutating func peek() -> Int {
        x
    }
    public var value: Int {
        mutating get {
            x
        }
        nonmutating set {}
    }
}

public struct Token: ~Copyable {
    public var raw: Int
}

public struct UncheckedBox: @unchecked Sendable {
    public var raw: Int
}

public enum Outcome {
    case ok
    case failed(code: Int, _ note: String)
}

public enum Code: Int {
    case ok = 1
    case failed = 2
}

indirect enum Tree {
    case leaf
    indirect case branch(left: Tree, right: Tree)
}

extension Point {
    public func shifted() -> Int {
        x
    }
}

public func paint(shape: any Equatable) -> some Equatable {
    shape
}

public func expand<each T: Equatable>(value: repeat each T) -> (repeat each T) {
    (repeat each value)
}

public func narrowed<T>(value: T) -> T where T: Equatable, T == @Sendable (Int) -> Void {
    value
}

public func marked<@available(iOS 15, *) T>(value: T) -> T {
    value
}

public func rethrowing(body: () throws -> Int) rethrows -> Int {
    try body()
}

public func joined(values: Int...) -> Int {
    values.first ?? 0
}

@freestanding(expression)
public macro stringify(_ value: Int) -> String = #externalMacro(
    module: "Macros",
    type: "StringifyMacro"
)

@propertyWrapper
public struct Wrapper<Value> {
    public var wrappedValue: Value
    public init(wrappedValue: Value) {
        self.wrappedValue = wrappedValue
    }
}

package func packaged() {}
internal func inner() {}
fileprivate func fileOnly() {}
private func secret() {}

enum Marker {
    case async
}

let marker: Marker = .async
let constructed = Array<Int>()

func outer() {
    typealias Local = Int
    func inner() {}
    final class Nested {}
    let local = 1
}
