package corpus.features

fun control(items: List<Int>): Int {
    if (items.isEmpty()) {
        return 0
    } else if (items.size == 1) {
        return items[0]
    } else {
        var i = 0
        while (i < items.size) {
            i++
        }
        do {
            i--
        } while (i > 0)
        outer@ for (item in items) {
            if (item < 0) continue
            if (item == 0) continue@outer
            if (item == 1) break
            if (item == 2) break@outer
            return@control item
        }
        for ((index, item) in items.withIndex()) {
            if (index == item) return item
        }
        try {
            items.first()
        } catch (e: NoSuchElementException) {
            0
        } catch (
            @Mark("c") other: RuntimeException
        ) {
            throw other
        } finally {
            i = 0
        }
    }
    val chosen = if (items.isEmpty()) 0 else items[0]
    val guarded = classify(items.firstOrNull() ?: "", items.firstOrNull() ?: 0)
    val subject =
        when (val head = items.firstOrNull()) {
            null -> 0
            else -> head
        }
    val subjectless =
        when {
            items.isEmpty() -> 0
            else -> 1
        }
    return chosen + guarded + subject + subjectless
}

fun classify(
    value: Any,
    n: Int,
): Int {
    val typed =
        when (value) {
            is String -> value.length
            is Int -> value
            !is Boolean -> 0
            else -> 1
        }
    val ranged =
        when (n) {
            0, 1 -> 0
            in 2..4 -> 1
            !in 5..6 -> 2
            else -> 3
        }
    return typed + ranged
}
