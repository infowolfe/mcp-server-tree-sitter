import 'dart:async';

// Statements live in functions. A top-level expression statement is illegal.
void statements(Object value, List<int> items) {
  ;
  if (items.isEmpty) {
    return;
  } else if (items.length == 1) {
    return;
  } else {
    ;
  }
  outer:
  while (items.isEmpty) {
    break outer;
    continue outer;
  }
  do {
    break;
  } while (false);
  assert(items.isNotEmpty);
  assert(items.isNotEmpty, 'items');
  try {
    throw StateError('fail');
  } on StateError catch (error, stack) {
    rethrow;
  } on Object {
  } catch (error) {
  } finally {}
  int local(int name) => name;
  int blockLocal(int name) {
    return name;
  }
  int declared = local(1), also = blockLocal(2);
  late int later = declared;
  const int fixed = 3;
  for (var i = 0; i < items.length; i++, i++) {
    continue;
  }
  int index = 0;
  for (index = 0; index < 1; index++) {}
  for (; index < 2; index++) {}
  for (var item in items) {}
  for (final int item in items) {}
  switch (value) {
    case 1:
      break;
    default:
      break;
  }
  var unused = <Object>[declared, also, later, fixed];
}

Iterable<int> syncGenerated() sync* {
  yield 1;
  yield* <int>[2, 3];
}

Stream<int> asyncGenerated() async* {
  yield 1;
  yield* Stream<int>.value(2);
}

Future<int> delayed(int name) async {
  return name;
}
