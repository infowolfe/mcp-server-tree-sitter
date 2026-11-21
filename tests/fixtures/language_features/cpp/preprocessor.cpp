// Preprocessor forms. Include directives keep the newline immediate.
#include "stddef.h"
#include <vector>
#define HEADER <vector>
#include HEADER
#define EXPAND(name) <name>
#include EXPAND(string)
#define VALUE 42
#define EMPTY
#define ADD(left, right) ((left) + (right))

#if defined(FEATURE) && defined GUARD
int feature_on = 1;
#elif !OTHER || (FLAG)
int feature_other = 2;
#else
int feature_off = 0;
#endif

#ifdef GUARD
int guarded = 1;
#elifdef OTHER_GUARD
int elifdefed = 2;
#elifndef THIRD_GUARD
int elifndefed = 3;
#else
int unguarded = 0;
#endif

#ifndef MISSING
int present = 1;
#endif

#pragma once
#line 10 "file.cpp"

// A line comment produces the comment node.
/* A block comment produces the same node. */
