object TypeForms {
  type Stable = pkg.Module.Name
  type Rooted = __root__.scala.Int
  type Generic = Map[
    String,
    List[Int],
  ]
  type TuplePair = (String, Int)
  type NamedPair = (name: String, age: Int)
  type FunctionShape = (Int, String) => Boolean
  type DirectFunction = Int => String
  type ContextFunction = ExecutionContext ?=> String
  type Polymorphic = [X: Ordering] => (X, X) => Boolean
  type Elem[Item] = Item match {
    case String => Char
    case Array[element] => element;
  }
  type IndentedElem[Item] = Item match
    case String => Char
    case Int => Long
  type Compound = Cloneable with Resettable
  type Refined = Box {
    def reset(): Unit
    type Item
  }
  type Chained = Box { type Item = String } { def label: Item }
  type Structural = { def fly(): Unit }
  type Infix = String Or Int
  type StarInfix = (left.type * right.type)
  type Upper[Bound <: AnyRef] = Bound
  type Lower[Bound >: Null] = Bound
  type Both[Bound >: Null <: AnyRef] = Bound
  type ViewBound[Bound <% Ordered[Bound]] = Bound
  type ContextBound[Bound: Ordering: Show] = Bound
  type NamedContext[Item: Monoid as evidence] = Item
  type GroupedContext[Item: {Ordering, Show}] = Item
  type Projected = List[Int]#Head
  type NestedProjection = Box[({ type Flip[Key] = Map[String, Key] })#Flip]
  type LiteralText = "hello"
  type LiteralNumber = 25
  type LiteralFlag = false
  type LiteralFloat = 0.5f
  type Singleton = TypeForms.type
  opaque type UserId = Int
  private opaque type Hidden >: String <: Any = String
  type Lambda = [Bound <: Any] =>> List[Bound]
  type Flipped = [Key, Value] =>> Map[Value, Key]
  type Existential = Map[Key, Value] forSome { type Key; type Value <: Key }
  type Applied = Box(42)
  type AnnotatedLiteral = "abc" @deprecated
  type AnnotatedNumber = List[7 @Ann]
  type Union = Foo | Bar & Baz
  type IntersectionRefinement = Cont[Int] & { type Item = Int }
  type WildcardBound = Map[?, ? <: [Key, Value] =>> Map[Key, Value]]
  type Capture = IterableOnce[Int]^{cap}
  type TwoCaps = Result^{reader, writer}
  type NarrowCapture = Object^{any.only[Shared].rd}
  type Reach = Future[Int]^{futures*}
  type PureArrow = Int -> String
  type ContextArrow = Int ?-> String
  type CapturedArrow = Int ->{console} String
  type CaptureVar >: {Reader, Writer} <: {Console}
  type BareCapture = {Console}
  type MathAlias = ¬[String]
  type CaptureParam = List[() ->{Cap} Unit]

  def namedArgs(value: Int): Unit = call[Key = Int, Value = String](value)

  def byNameCaptured(value: ->{any} Item): Item = value
}

class TypeParameters[Bound >: Null <: AnyRef, +Out, -In](
    delayed: => Item,
    repeated: Item*,
)

trait CaptureAlias {
  type Capability^
}

class KindBound[Cap^ <: Any] {
  type Wrapped[Cap^]
}
