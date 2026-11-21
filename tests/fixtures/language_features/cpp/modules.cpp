module;
#include <vector>
export module demo.api:part;
import demo.api;
export import :part;
export import <string>;
export import "local.h";
export int exported() { return 1; }
export {
    int one() { return 1; }
    int zero() { return 0; }
}
export namespace greet {
int hello() { return 1; }
}
module :private;
int secret() { return 2; }
