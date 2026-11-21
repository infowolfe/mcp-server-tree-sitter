// Preprocessor forms. Includes and the module import sit in a skipped group so
// this file does not open Foundation or any header.

/* block comment stays in the tree as its own node */

#if 0
#include "local.m"
#include <Local.h>
#import "local.m"
@import LocalKit;
#endif

#define FLAG 1
#define BARE
#define ADD(left, right) ((left) + (right))
#define LOG(fmt, ...) fmt

#if defined(FLAG)
int enabled;
#elif FLAG > 1
int other;
#else
int fallback;
#endif

#ifdef FLAG
int on;
#elifdef OTHER
int alt;
#else
int off;
#endif

#ifndef MISSING
int present;
#endif

#undef FLAG
#pragma mark section
# 1 "preprocessor.m" 1

@interface Root
@end
