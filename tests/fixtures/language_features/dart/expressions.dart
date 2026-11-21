import 'dart:async';

// Expressions, including closures, cascades, and constructor tearoffs.
class Box<T> {
  final T value;
  const Box(this.value);
  const Box.named(this.value);

  T read() {
    return this.value;
  }

  String parent() {
    return super.toString();
  }
}

class Point {
  final int x;
  const Point(this.x);
  const Point.named(this.x);
  static const Point origin = Point(0);
}

Point shorthand() {
  Point named = .named(1);
  Point created = const .new(0);
  Point constant = .origin;
  return named;
}

void tearoffs() {
  var plain = Box.new;
  var typed = Box<int>.new;
  var made = Box<int>.named(1);
  var invoked = Box.new(1);
  var built = new Box<int>(1);
  var constant = const Box<int>(1);
  var namedNew = new Box<int>.named(1);
  var namedConst = const Box<int>.named(1);
  var unused = <Object>[plain, typed, made, invoked, built, constant, namedNew, namedConst];
}

num arithmetic(num left, num right) {
  var added = left + right;
  var subtracted = left - right;
  var multiplied = left * right;
  var divided = left / right;
  var remainder = left % right;
  var truncating = left ~/ right;
  var shifted = left.toInt() << 1 >> 1 >>> 1;
  var bits = left.toInt() & 1 ^ 1 | 1;
  var mixed = left + 1 - 2 * 3 / 4 % 5 ~/ 6;
  return added + subtracted + multiplied + divided + remainder + truncating + shifted + bits + mixed;
}

bool relations(num left, num right, bool flag) {
  var ordered = left < right && left > right && left <= right && left >= right;
  var equal = left == right && left != right;
  var logic = flag && false || true;
  var tested = left is num && left is! String;
  var cast = left as num?;
  return ordered || equal || logic || tested || cast != null;
}

int mutate(int current, int? optional, List<int> items, List<int>? maybe) {
  current = 1;
  current += 1;
  current -= 1;
  current *= 2;
  current ~/= 1;
  current %= 2;
  current <<= 1;
  current >>= 1;
  current >>>= 1;
  current &= 1;
  current ^= 1;
  current |= 1;
  optional ??= 1;
  current++;
  current--;
  ++current;
  --current;
  var negative = -current;
  var flipped = ~current;
  var negated = !maybe!.isEmpty;
  var grouped = (current);
  var indexed = items[0];
  var nullIndex = maybe?[0];
  var missing = current ?? optional ?? 0;
  var chosen = items.isEmpty ? 0 : current;
  var thrown = items.isEmpty ? throw StateError('empty') : current;
  var assigned = items.isEmpty ? current = 0 : current;
  items[0] = current;
  items[0] += 1;
  var cascaded = items..[0] = current..length;
  var nullCascade = maybe?..add(current);
  var called = greet(name: current, extra: optional);
  var unused = <Object>[negative, flipped, negated, grouped, indexed, nullIndex, missing, chosen, thrown, assigned, cascaded, nullCascade, called];
  return current;
}

int greet({required int name, int? extra}) {
  return name + (extra ?? 0);
}

int closures(int name) {
  var arrow = (int value) => value;
  var block = (int value) {
    return value;
  };
  var generic = <T>(T value) => value;
  var asyncArrow = (int value) async => value;
  var generated = () sync* {
    yield name;
  };
  return arrow(name) + block(name) + generic(name) + generated().first + asyncArrow.hashCode;
}

Future<int> awaited(int name) async {
  return await Future<int>.value(name);
}
