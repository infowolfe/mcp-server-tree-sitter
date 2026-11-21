fun paren() {
    (a, b) = expr
}

fun index() {
    [a, b] = expr
}

fun guard(x: Any) {
    when (x) { is String if x.length > 0 -> 1 }
}

expect class Foo

actual fun greet(name: String): String = name
