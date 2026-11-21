#!/usr/bin/env node
// Sloppy script: hashbang, HTML comments, and `with` are legal here and not in modules.
<!-- legacy open
var declared = 1, bare;
-->

with (declared) {
  bare = declared;
}

debugger;

if (bare) {
  declared = bare;
}

outer: for (var index = 0; index < 1; index++) {
  if (index) {
    continue outer;
  } else {
    break outer;
  }
}

inner: {
  break inner;
}

do {
  bare = null;
} while (false);

while (false) {
  bare = undefined;
}

switch (declared) {
  case 0:
    break;
  case 1:
    ;
    break;
  default:
    break;
}

try {
  throw declared;
} catch (error) {
  bare = error;
} finally {
  declared = 0;
}

try {
  declared = bare;
} catch {
  bare = declared;
}

;
