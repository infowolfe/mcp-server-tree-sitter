package demo.definitions

@deprecated("prefer Speaker", "1.0")
open class Speaker @Inject() (
    val name: String,
    extra: Int = 0,
)(using context: Context)
    extends Base(name)
    derives Encoder, demo.Codec {
  self: Logger =>

  private[Speaker] override def speak: String = name

  @transient @volatile var counter: Int = 0

  @throws(classOf[Error])
  def greet(times: Int, erased flag: Boolean = false)(using token: Token): String = {
    val text, label: String = name
    val head :: tail = text
    text
  }

  inline val constant: Boolean = true

  def byName(value: => Int, repeated: Int*): Int = value

  def interleave(key: Key)[Value >: key.Value](default: Value): Value = default
}

final case class Point(x: Int, y: Int)

case object Origin

class EmptyClauses()() {}

trait Resettable extends Logger with Closeable derives CanEqual {
  def reset(): Unit

  def abstractShape(value: Int): String

  val declared, also: Int

  var pending: String
}

transparent trait Pure extends Any {
  this: Pure =>
  def test: Int = 1
}

into trait Explicit {
  val into: Int
}

trait EmptySelf {
  self: Node =>
}

enum Color derives CanEqual {
  kind =>

  case Red, Green
  @deprecated("custom", "2") case Custom(value: Int) extends Color
  private case External(override val label: String) extends Color
}

enum Bomb {
  case Kaboom
}

object Operations {
  extension (value: Int)
    def doubled: Int = value + value
  end extension

  extension [Element](items: List[Element]) def first: Element = items.head

  inline infix private def combine(left: Int, right: Int): Int = left + right

  erased def erasedMarker: Int = 1

  def withUsing(using erased token: Token): Int = 0

  def erasedOnly(using erased Int): Int = 0

  def functionErased(convert: (erased Int) => Int): Int = convert(1)

  given intShow: Show[Int] with {
    def show(value: Int): String = value.toString
  }

  given listShow[Element: Show as evidence]: Show[List[Element]] with {
    def show(items: List[Element]): String = items.toString
  }

  given (using width: Int): String = width.toString

  given Context = context

  given Show[String] = identity

  given literalTag: "ok" = "ok"

  given (tracked val width: IntWidth) => IntCandidate = ???

  given [Item: Show] => Show[List[Item]] = ???

  given ops: Builder() with Printer
}

class Secondary(val value: Int) {
  def this() =
    this(0)
  end this
}

class Wide(
    val left: Int,
    val right: Int,
)
end Wide

class Tracked(tracked val capability: Cap) {
  tracked val tracked: Int = 1
}

object EndMarkers:
  def choose(value: Int): Int = value match
    case found => found
  end choose

  val matched = value match
    case found => found
  end match

  var stored =
    1
  end val

  given Box =
    new Box:
      def label: String = "box"
      end label
    end new
  end given
end EndMarkers

object Operators {
  def unary_! : Boolean = true

  def :: : Int = 1

  def `match` : Int = 1

  val +: = collection.+:

  type ::[+Element] = List[Element]

  def ひらがな: Int = 1
}
