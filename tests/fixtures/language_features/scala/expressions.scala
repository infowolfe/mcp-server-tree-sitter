object Expressions {
  def run(seed: Int, items: List[Int], name: String): Int = {
    val called = greet(seed, items.head)
    val blocked = greet { seed + 1 }
    val cased = items.exists { case (index, _) => index > 0 }
    val colon = items.map: item =>
      item + 1
    val colonCases = items.map:
      case item => item
    val contextColon = items.fold: ctx ?=>
      val total = seed
      total
    var slot = 0
    slot = seed + 1
    slot =
      val extra = 2
      extra
    items.head = seed
    val chosen = if (seed > 0) seed else 0
    val branched =
      if seed > 0 then seed
      else if seed < 0 then -seed
      else 0
    val matched = seed match {
      case 0 => 1
      case found if found > 1 => found
      case _ =>
        val fallback = 0
        fallback
    }
    val indented = seed match
      case 0 => 1
      case other => other
    val attempted =
      try seed
      catch { case error: RuntimeException => 0 }
      finally slot = 0
    while (slot < 1) slot = slot + 1
    while slot < 2 do slot = slot + 1
    do { slot = slot - 1 } while (slot > 0)
    do slot = slot + 1 while (slot < 3)
    val generated = for {
      item <- items
      if item > 0
      doubled = item + item
    } yield doubled
    val yielded = for item <- items yield item + 1
    val drawn = for (item ← items) yield item
    val field = items.head.length
    val built = new StringBuilder
    val configured = new Buffer(seed, name)
    val anonymous = new {
      val seedValue: Int = 1
    } with Marker
    val fresh = new Marker:
      def label: String = "fresh"
    val blank = new:
      def label: String = "blank"
    val added = seed max items.length
    val summed = seed + items.length * 2
    val negated = -seed
    val flipped = !false
    val shouted = name toUpperCase
    val ascribed = seed: Int
    val annotated = (seed: @unchecked)
    val lambda = (value: Int, step: Int) => value + step
    val wild = _ => 2
    val contextLambda = (value: Int) ?=> value
    val poly = [X: Ordering] => (left: X, right: X) => left
    val braced = { (value: Int) =>
      val next = value + 1
      next
    }
    val generic = List[Int](seed)
    val pair = (seed, slot)
    val wrapped = (seed)
    val empty = ()
    val eta = greet _
    val spread = combine(items*)
    val legacySpread = combine(items: _*)
    val quoted = '{ ${seed} }
    val text = s"hello $name ${name.length}"
    val formatted = f"seed=$seed%04d"
    val rawText = raw"keep \n ${name}"
    val plain = "line\n\t\u0041"
    val blockText = """not interpolated $name \n"""
    val number = 150_000
    val hex = 0xFF_AA
    val binary = 0b1000_0001L
    val fraction = 3.14
    val separated = 1_000.5e1_0
    val tiny = .5D
    val flag = true
    val letter = 'c'
    val escapedLetter = '\n'
    val missing = null
    val symbolic = seed ∪ slot
    val backticked = items `++` List(seed)
    if (seed < 0) then return 0
    throw new RuntimeException("stop")
  }

  def expand: Int = macro Macros.expand

  inline def inspect(inline message: String): Any =
    ${ inspectCode('message, 'null, 'true, 'false, 'this) }

  def quotedTypes(tree: Any): Unit = tree match {
    case '[type element; List[element]] => ()
    case '[Int] => ()
    case _ => ()
  }
}
