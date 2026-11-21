#include <stdio.h>

#define LIMIT 8
#define ADD(left, right, ...) ((left) + (right))

#if defined(FEATURE) && !defined(DISABLED)
static int feature_value = 1;
#elif defined(OTHER)
static int feature_value = 2;
#elifdef EXTRA
static int feature_value = 3;
#else
static int feature_value = 0;
#endif

#ifdef FEATURE
static int ifdef_value = 1;
#else
static int ifdef_value = 0;
#endif

#pragma STDC FENV_ACCESS OFF
#undef DISABLED
#line 1

#if 0
#error skipped
#endif

int preproc_ready(void) {
    return feature_value + ifdef_value;
}
