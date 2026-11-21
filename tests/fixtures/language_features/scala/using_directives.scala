//> using scala 3.3.0
//> using jvm graalvm:21
//> using dep com.example:catalog:1.2.3,url=https://example.com/catalog
//> using exclude "samples/*" "*/drafts/*"
// A line comment, not a directive: //>usingScala stays text.
/* block comment that also mentions a // line */

object DirectiveHost {
  val marker: Int = 1
}
