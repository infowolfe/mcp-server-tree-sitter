object Patterns {
  def classify(value: Any, city: City): String = value match {
    case 1 | "one" => "alt"
    case count: Int => count.toString
    case _: String | _: Char => "text"
    case (left, right) => left.toString
    case (name = "Ada", age = years) => years.toString
    case Email(sender, title, _) => sender.toString
    case City(name = "Hoboken") => city.toString
    case Foo[Int](item) => item.toString
    case Object.Constant => "stable"
    case head :+ tail => head.toString
    case found @ Box(1) => found.toString
    case nested @ (inner @ (leaf, _: Extra)) => leaf.toString
    case Array(item: Int, _*) => item.toString
    case () => "unit"
    case null => "null"
    case true => "true"
    case 'c' => "char"
    case 3.14 => "float"
    case s"id:$id" => id
    case q"${bound @ Name(_)}" => bound.toString
    case '{ ${expr} } => "quote"
    case _ => "other"
  }

  def generated(values: Option[Int]): Unit =
    for
      given Int <- values
    yield ()
}
