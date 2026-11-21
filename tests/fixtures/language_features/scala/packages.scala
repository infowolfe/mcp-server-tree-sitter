package demo.features

package nested {
  object NestedMarker
}

package indented:
  object IndentedMarker
end indented

package object helpers {
  val greeting: String = "hello"

  package object inner {
    val depth: Int = 2
  }
}

import scala.collection.immutable.{List, Map, ::}
import scala.collection.immutable._
import scala.util.{Try => Attempt, Success => _}
import scala.util.Failure as Failed
import scala.util.control.NonFatal as _
import scala.Predef.{*, given}
import scala.math.Ordering.Implicits.given Ordering[Int]
import scala.math.given
import io.circe.export.Exported
import sttp.tapir.generated.reuse.enum.Status
import Opts.+

object ExportHost {
  export helpers.greeting
  export scala.util.{Try as _, *}
  export scala.Predef.ArrowAssoc as Pair
  export scala.Predef.println as _
}
