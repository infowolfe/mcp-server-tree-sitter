// Patterns, switch expressions, and if-case.
import 'dart:core' as core;

class Point {
  final int x;
  final int y;
  const Point(this.x, this.y);
}

class Foo {
  static const Foo bar = Foo();
  const Foo();
}

enum Hue { red, green }

String hueName(Hue hue) {
  return switch (hue) {
    .red => 'red',
    .green => 'green',
  };
}

void patterns(Object value, List<(int, int)> pairs) {
  switch (value) {
    case 1:
      break;
    case -2:
      break;
    case 1.5:
      break;
    case 0x10:
      break;
    case true:
      break;
    case false:
      break;
    case null:
      break;
    case 'text':
      break;
    case #symbol:
      break;
    case int n when n > 0:
      break;
    case var checked?:
      break;
    case var asserted!:
      break;
    case var cast as int:
      break;
    case [var head, ..., int tail]:
      break;
    case <int>[1, ...]:
      break;
    case {'k': var mapped, ...}:
      break;
    case (int left, String right):
      break;
    case (x: var px, y: var py):
      break;
    case Point(x: var ox, y: var oy):
      break;
    case Foo.bar:
      break;
    case core.Duration.zero:
      break;
    case const [1]:
      break;
    case const {'a': 1}:
      break;
    case const {1}:
      break;
    case const Point(1, 2):
      break;
    case 1 || 2:
      break;
    case 3 && 4:
      break;
    case > 0 && < 10:
      break;
    labeled:
    case == 1:
      break;
    case != 0:
      break;
    case >= 0:
      break;
    case <= 0:
      break;
    case _:
      break;
    default:
      break;
  }
  var described = switch (value) {
    1 => 'one',
    _ => 'other',
  };
  if (value case int matched when matched > 0) {
    described = '$matched';
  } else if (value case [var only]) {
    described = '$only';
  }
  var (left, right) = (1, 2);
  (left, right) = (3, 4);
  var [first, second] = <int>[1, 2];
  [first, second] = <int>[3, 4];
  var {'k': key} = <String, int>{'k': 1};
  final (int bound, int other) = (5, 6);
  for (var (a, b) in pairs) {}
  for (final [item] in <List<int>>[<int>[1]]) {}
  var unused = <Object>[described, left, right, first, second, key, bound, other];
}
