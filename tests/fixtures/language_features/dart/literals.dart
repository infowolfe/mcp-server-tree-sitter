// Numeric, string, symbol, collection, and record literals.
const int decimal = 42;
const int separated = 1_000_000;
const int hex = 0xFF;
const int hexUpper = 0X0a;
const double fraction = 1.5;
const double leadingDot = .5;
const double exponent = 1e10;
const double signedExponent = 1.5e-2;
const double positiveExponent = 2E+3;
const bool yes = true;
const bool no = false;
const Object? nothing = null;
const String plain = "double quotes";
const String single = 'single quotes';
const String multi = """two
lines""";
const String multiSingle = '''also
two''';
const String raw = r"raw\n";
const String rawSingle = r'raw';
const String rawMulti = r"""raw
multi""";
const String adjacent = "a" "b" 'c';
const Object symbol = #foo;
const Object dottedSymbol = #foo.bar.baz;
const Object operatorSymbol = #==;
const Object indexSymbol = #[];
const Object assignIndexSymbol = #[]=;
const Object addSymbol = #+;
const List<int> constList = <int>[1, 2];
const Map<String, int> constMap = <String, int>{'a': 1};
const Set<int> constSet = <int>{1, 2};
const Object constRecord = const (1, 2);

String interpolated(String name) {
  return "Hello $name ${name.length}\n\t\x41\u0041";
}

List<int> collected(int? maybe, List<int>? extra) {
  return <int>[
    1,
    ...<int>[2],
    ...?extra,
    if (maybe != null) maybe else 0,
    if (maybe != null) maybe,
    for (var i = 0; i < 1; i++) i,
    for (var item in constList) item,
    ?maybe,
  ];
}

Map<String, int> mapped(int? maybe) {
  return <String, int>{
    'a': 1,
    ...{'b': 2},
    ?'c': 3,
    'd': ?maybe,
  };
}

Object records() {
  var empty = ();
  var single = (1,);
  var pair = (1, 2);
  var named = (left: 1, right: 2);
  var mixed = (1, name: 'one');
  return <Object>[empty, single, pair, named, mixed];
}
