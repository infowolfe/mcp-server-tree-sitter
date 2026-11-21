/// Library directive, configurable imports, exports, and a part.
@pragma('vm:entry-point')
library features.directives;

import 'dart:async' deferred as async_lib show Future, Stream hide Timer;
import 'dart:collection' as collection show HashMap hide MapBase;
import 'dart:core' as core;
import 'src/vm.dart'
    if (dart.library.html) 'src/html.dart'
    if (dart.library.js_interop) 'src/js.dart'
    as platform
    show Platform
    hide exit;
import 'src/optional.dart' if (dart.library.io == 'true') 'src/io_optional.dart';
export 'src/other.dart' show Other, Extra hide Hidden;
export 'src/configured.dart' if (dart.library.js) 'src/js.dart';
part 'part_of_name.dart';

/* A block comment is not documentation. */

/// Annotated entry kept so this library is more than directives.
@core.Deprecated('exercise')
@deprecated
void entry() {}
