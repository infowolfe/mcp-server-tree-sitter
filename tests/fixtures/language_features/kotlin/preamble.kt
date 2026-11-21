#!/usr/bin/env kotlin
@file:Suppress(
    "unused",
    "UNUSED_PARAMETER",
    "UNUSED_VARIABLE",
    "UNUSED_EXPRESSION",
    "UNUSED_ANONYMOUS_PARAMETER",
    "UNCHECKED_CAST",
)
@file:JvmName("CorpusFeatures")

package corpus.features

import kotlin.collections.*
import kotlin.collections.List
import kotlin.collections.Map as StringMap

// line comment kept so the comment node is in the tree
// block comment kept so the multiline comment node is in the tree

typealias Name = String
typealias BoxOf<T> = List<T>

@Target(
    AnnotationTarget.CLASS,
    AnnotationTarget.ANNOTATION_CLASS,
    AnnotationTarget.FUNCTION,
    AnnotationTarget.PROPERTY,
    AnnotationTarget.FIELD,
    AnnotationTarget.VALUE_PARAMETER,
    AnnotationTarget.PROPERTY_GETTER,
    AnnotationTarget.PROPERTY_SETTER,
    AnnotationTarget.CONSTRUCTOR,
    AnnotationTarget.TYPE,
    AnnotationTarget.TYPE_PARAMETER,
    AnnotationTarget.EXPRESSION,
    AnnotationTarget.LOCAL_VARIABLE,
)
@Retention(AnnotationRetention.SOURCE)
@Repeatable
annotation class Mark(
    val value: String = "mark",
)

annotation class Ints(
    val values: IntArray,
)

@Ints([1, 2, 3])
fun tagged(): Int = 1

@[Mark("a") Mark("b")]
fun multiAnnotated(
    @Mark("p") name:
        @Mark("t")
        String,
):
    @Mark("ret")
    String = name

fun aliasUser(entries: StringMap<String, Int>): Int = entries.size

const val MAX: Int = 1_000
