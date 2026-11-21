package corpus.features

interface Named {
    fun label(): String
}

fun interface Sam {
    fun accept(value: String)
}

@JvmInline
value class UserId(
    val raw: String,
)

annotation class Tag(
    val value: String = "tag",
)

open class Parent(
    val n: Int,
) {
    constructor() : this(0)

    init {
        val seen = n
    }

    open fun id(): Int = 1

    companion object Factory : Named {
        override fun label(): String = "factory"

        const val LIMIT: Int = 3
    }

    inner class Inner {
        fun outer(): Parent = this@Parent

        fun self(): Inner = this@Inner
    }
}

class Child : Parent {
    constructor(n: Int) : super(n) {
        val created = n
    }

    constructor() : this(1)

    override fun id(): Int = super.id() + super<Parent>.id()
}

class Delegating(
    private val inner: Named,
) : Named by inner {
    override fun label(): String = "delegated"
}

class Holder(
    @param:Mark("p")
    @property:Mark("pr")
    @field:Mark("f")
    @get:Mark("g")
    val name: String,
    @set:Mark("s")
    @setparam:Mark("sp")
    var mode: String = "m",
) {
    @delegate:Mark("d")
    val lazyName: String by lazy { name }

    lateinit var late: String

    var score: Int = 0
        get() = field
        private set(value) {
            field = value
        }

    val doubled: Int
        get() = score * 2
}

abstract class Abs {
    abstract fun go(): Int

    protected open fun step(): Int = 1

    internal final fun done(): Int = 0
}

class Impl : Abs() {
    public override fun go(): Int = 1

    override fun step(): Int = 2
}

data class Box<out T>(
    val value: T,
)

class Contra<in T>

class Co<
    out @Mark("tp")
    T : Any,
>

sealed class Result {
    data class Ok(
        val value: Int,
    ) : Result()

    object Err : Result()
}

enum class Color(
    val rgb: Int,
) {
    RED(0xFF0000) {
        override fun shade(): Int = rgb
    },
    GREEN(0x00FF00),
    ;

    open fun shade(): Int = rgb
}

class Sorted<T>(
    val value: T,
) where T : Comparable<T>

object Singleton : Named {
    override fun label(): String = "singleton"
}

external fun nativeSize(): Int

private tailrec fun down(
    n: Int,
    acc: Int = 1,
): Int = if (n <= 0) acc else down(n - 1, acc * n)

internal inline fun <
    @Mark("rf")
    reified T,
> erased(value: T): T = value

public infix fun Int.plusName(name: String): String = "$this$name"

operator fun Int.plus(name: String): String = "$this$name"

suspend fun load(): String = "ok"

inline fun higher(
    noinline block: () -> Unit,
    crossinline after: () -> Unit,
) {
    block()
    after()
}

fun spread(vararg items: Int): Int = items.size

fun @receiver:Mark("r") String.marked(): Int = length

val String.half: Int
    get() = length / 2

var String.echo: String
    get() = this
    set(value) {}

fun <T> first(value: T): T where T : CharSequence, T : Comparable<T> = value

fun <T> nn(value: T & Any): T & Any = value

fun <T> parenNn(value: T & (Any)): T & (Any) = value

fun types(
    items: List<out CharSequence>,
    sink: MutableList<in String>,
    star: List<*>,
    block: (String) -> Int,
    named: (name: String) -> Int,
    ext: String.(Int) -> Int,
    sus: suspend (String) -> Int,
    wrapped: ((String) -> Int)?,
    recv: (String.() -> Int)?,
    boxed: BoxOf<Int>,
): Int = block(items.first().toString())
