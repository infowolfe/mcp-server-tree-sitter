// Classes, mixins, enums, extensions, extension types, and typedefs.
external int externalTop;
external final int externalFinalTop;
external int externalFunction(int name);

const int topConst = 1;
final int topFinal = 2;
late final int topLateFinal = 3;
late int topLate = 4;
int topInitialized = 5, alsoInitialized = 6;
var inferredTop = 7;

int get topGetter => topConst;

set topSetter(int value) {
  topLate = value;
}

T identity<T extends num>(T name) => name;

abstract class Base {
  Base(this.origin);
  Base.named(this.origin);
  final int origin;
  void ping() {}
  int get size => origin;
  set size(int value) {}
}

interface class Marker {}

class Pair {
  final int x;
  final int y;
  Pair(this.x, this.y) {
    assert(x >= 0);
  }
  Pair.withInit(int raw) : x = raw, this.y = raw, assert(raw > 0, 'raw') {}
  Pair.named(this.x, {required this.y});
  Pair.optional([this.x = 0, this.y = 0]);
  Pair.redirect() : this(1, 2);
  Pair.redirectNamed() : this.named(1, y: 2);
  const Pair.constant(this.x, this.y);
  factory Pair.fact(int x) => Pair(x, x);
  factory Pair.block(int x) {
    return Pair(x, x);
  }
  factory Pair.redirectFact(int x, {required int y}) = Pair.named;
  const factory Pair.constFact(int x, int y) = Pair.constant;
  external Pair.external();
  external const Pair.externalConst(int x, int y);
  external factory Pair.externalFact();
  int get sum => x + y;
  set sum(int value) {}
  static const int zero = 0, one = 1;
  static final int two = 2;
  static late final int three = 3;
  static late int four = 4;
  static int five = 5;
  static int get six => 6;
  static set six(int value) {}
}

class Child extends Pair implements Marker {
  final int extra;
  Child(super.x, super.y, this.extra) : assert(extra > 0, 'extra');
  Child.superNamed(int x) : extra = x, super.named(x, y: x);
  Child.superCall(int x) : extra = x, super(x, x);
  const Child.constant(int x, int y, this.extra) : super.constant(x, y);
  int read() => this.extra;
}

class Mixed = Base with Extra;

class MixedGeneric<T> = Base with Extra implements Marker;

mixin Extra on Base implements Marker {
  int mixed() => origin;
}

base mixin BaseExtra {
  int only() => 1;
}

mixin class MixClass {}

abstract mixin class AbstractMixClass {}

base mixin class BaseMixClass {}

sealed class Sealed {}

final class FinalClass {}

base class BaseClass {}

abstract base class AbstractBase {}

abstract interface class AbstractInterface {}

abstract final class AbstractFinal {}

class Members {
  int instanceField = 1;
  late final int lateFinal = 2;
  late int lateField = 3;
  final int fin = 4;
  covariant int cov = 5;
  external int extField;
  external final int extFinal;
  external int extMethod();
  external int get extGetter;
  external set extSetter(int value);
}

class Ops {
  int value;
  Ops(this.value);
  Ops operator +(Ops other) => Ops(value + other.value);
  Ops operator -(Ops other) => Ops(value - other.value);
  Ops operator *(Ops other) => Ops(value * other.value);
  Ops operator /(Ops other) => Ops(value);
  Ops operator %(Ops other) => Ops(value % other.value);
  Ops operator ~/(Ops other) => Ops(value ~/ other.value);
  Ops operator <<(Ops other) => Ops(value << other.value);
  Ops operator >>(Ops other) => Ops(value >> other.value);
  Ops operator >>>(Ops other) => Ops(value >>> other.value);
  Ops operator &(Ops other) => Ops(value & other.value);
  Ops operator |(Ops other) => Ops(value | other.value);
  Ops operator ^(Ops other) => Ops(value ^ other.value);
  bool operator <(Ops other) => value < other.value;
  bool operator >(Ops other) => value > other.value;
  bool operator <=(Ops other) => value <= other.value;
  bool operator >=(Ops other) => value >= other.value;
  @override
  bool operator ==(Object other) => other is Ops && other.value == value;
  @override
  int get hashCode => value;
  int operator ~() => ~value;
  int operator [](int index) => value;
  void operator []=(int index, int value) {}
  int operator -() => -value;
}

extension StringBits on String {
  int get doubledLength => length * 2;
}

extension on int {
  int get plusOne => this + 1;
}

extension type Wrapper(int value) implements Marker {
  int get doubled => value * 2;
}

extension type const ConstWrap(int value) {}

extension type Named.id(int value) {}

extension type Fresh.new(int value) {}

extension type GenericWrap<T extends num>(T value) {}

enum Hue { red, green, blue }

enum Mass {
  earth(1),
  mars.alt(2);
  final int n;
  const Mass(this.n);
  const Mass.alt(this.n);
  int get doubled => n * 2;
}

typedef IntFunc = int Function(int name, [int extra]);
typedef NamedFunc = void Function({required int name, int other});
typedef GenFunc = T Function<T extends num>(T name);
typedef NullableFunc = int Function(int)?;
typedef NestedFunc = int Function(int) Function(String);
typedef MaybeInt = int?;
typedef PairRecord = (int, String name);
typedef NamedRecord = ({int a, String b});
typedef MixedRecord = (int, {String name});
typedef EmptyRecord = ();
typedef SingleRecord = (int,);
typedef NullableRecord = (int,)?;

class Box<@Deprecated('bound') T extends num> {
  void take(@Deprecated('name') T name) {}
}
