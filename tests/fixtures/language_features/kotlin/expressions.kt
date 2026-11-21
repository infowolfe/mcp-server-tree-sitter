package corpus.features

class Grid {
    operator fun get(
        row: Int,
        col: Int,
    ): Int = row + col

    operator fun set(
        row: Int,
        col: Int,
        value: Int,
    ) {}
}

class Vec(
    val x: Int,
) {
    operator fun plus(other: Vec): Vec = Vec(x + other.x)

    infix fun dot(other: Vec): Int = x * other.x
}

fun decorate(block: (Int) -> Int): Int = block(1)

fun expressions(
    items: List<Int>,
    any: Any,
    flag: Boolean,
    extra: IntArray,
): Int {
    // line comment
    /* multiline
       comment */
    val ch = '\n'
    val uni = '\u0041'
    val plain = "plain"
    val escaped = "a\nb\t\"\\"
    val name = "x"
    val interp = "hi $name and ${name.length}"
    val raw = """
        line $name
        ${1 + 2}
    """
    val a = 1 + 2 - 3
    val b = 2 * 3 / 4 % 5
    val c = 1..10
    val open = 1..<10
    val bound = 4
    val paired = 1 to 2
    val fallback = items.firstOrNull() ?: 0
    val cast = any as String
    val safeCast = any as? String
    val isString = any is String
    val isNot = any !is String
    val contained = 1 in items
    val missing = 1 !in items
    val compared = a > b && b < bound || a == 1 && a != 0 && a === a && a !== any && a >= b && a <= bound
    val negated = !flag
    val negative = -a
    val positive = +a
    var q = 1
    q++
    ++q
    q--
    --q
    q = 2
    q += 1
    q -= 1
    q *= 2
    q /= 2
    q %= 2
    val head = items[0]
    val grid = Grid()
    val cell = grid[0, 1]
    grid[0, 1] = 3
    val length = "ab".length
    val maybe: String? = "z"
    val safe = maybe?.length
    val forced = maybe!!
    val grouped = (1 + 2)
    val memberRef = String::length
    val localRef = ::expressions
    val classRef = String::class
    val spread = spread(1, *extra)
    val explicit = listOf<Int>(1)
    val namedArg = spread(items = extra)
    val lambda = { n: Int -> n }
    val destructured: (Pair<Int, Int>) -> Int = { (left, right) -> left }
    val anon = fun(n: Int): Int = n
    val anonRecv = fun String.(n: Int): Int = this.length + n
    val suspending: suspend () -> Unit = suspend {}
    val obj =
        object {
            val zed = 1
        }
    val runner =
        object : Named {
            override fun label(): String = "anon"
        }
    val labeled = items.map label@{ it }
    val annotated =
        decorate
    @Mark("m")
    { it }
    val (left, right) = 1 to 2
    val vec = Vec(1) + Vec(2)
    val dotted = vec dot Vec(3)
    val hex = 0xFF
    val bin = 0b1010
    val longLit = 1L
    val hexLong = 0xFFL
    val unsigned = 1u
    val unsignedLong = 2uL
    val hexUnsigned = 0xFFu
    val real = 1.5
    val realFloat = 1.5f
    val scientific = 1e-2
    val yes = true
    val no = false
    val nil = null
    return a + head + length + fallback + cell + grouped + annotated + left + right + hex +
        bin + longLit.toInt() + unsigned.toInt() + real.toInt() +
        if (yes) {
            1
        } else {
            0 +
                if (no) {
                    0
                } else {
                    1 + obj.zed + runner.label().length + vec.x + dotted +
                        (safe ?: 0) + forced.length + spread + explicit.size + namedArg + lambda(1) +
                        destructured(paired) + anon(1) + "ab".anonRecv(1) + cast.length +
                        (safeCast?.length ?: 0) +
                        if (isString) {
                            1
                        } else {
                            0 +
                                if (isNot) {
                                    0
                                } else {
                                    1 +
                                        if (contained) {
                                            1
                                        } else {
                                            0 +
                                                if (missing) {
                                                    0
                                                } else {
                                                    1 +
                                                        if (compared && negated.not()) {
                                                            1
                                                        } else {
                                                            0 +
                                                                negative + positive + q + interp.length + raw.length + plain.length +
                                                                escaped.length +
                                                                ch.code + uni.code + hexLong.toInt() + unsignedLong.toInt() +
                                                                hexUnsigned.toInt() +
                                                                realFloat.toInt() + scientific.toInt() + name.length + (nil ?: 0).hashCode() +
                                                                c.first + open.first + bound + suspending.hashCode() + memberRef.hashCode() +
                                                                localRef.hashCode() + classRef.hashCode()
                                                        }
                                                }
                                        }
                                }
                        }
                }
        }
}
