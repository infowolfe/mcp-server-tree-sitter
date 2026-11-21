// Expressions and literals. Operators below are the ECMAScript set TSX accepts.
const left = 1;
const right = 2;
const source: {
  prop?: number;
  renamed?: number;
  Widget?: new (value?: string) => object;
  [index: number]: number;
} = { prop: 1, renamed: 2 };
let index = 0;
let target = 0;
const items = [1];
let renamed = 0;
let first = 0;
const key = "k";
const shorthand = 1;
const value = "word";
const flag = true;
let enabled = false;
function tag(template: TemplateStringsArray, inserted: number): string {
  return template.join(String(inserted));
}
class Widget<T = string> {
  constructor(_value?: T) {}
}
function factory<T>(input: T): T {
  return input;
}

const missing = false;
const empty = null;
const unset = undefined;
const integer = 1;
const fraction = 1.5e-2;
const hex = 0xff;
const binary = 0b1010;
const octal = 0o755;
const bigint = 1n;
const text = "a\n\u0041\x42\u{1F600}";
const other = "plain";
const pattern = /[a-z\]]+/gi;
const built = `id-${integer}\n`;
const called = tag`hello ${integer}`;
const sum = left + right - left * right / 1 % 1 ** 1;
const bits = left << 1 >> 1 >>> 1 & 1 | 1 ^ 1;
const compared =
  left < right && left <= right && left > right && left >= right;
const equal = left === right || left !== right;
const fallback = left ?? right;
const related = left instanceof Widget || "k" in source;
const signed = +integer;
const negated = -integer;
const inverted = !flag;
const flipped = ~integer;
const typed = typeof integer;
const discarded = void 0;
const removed = delete source.prop;
const updated = ++index;
index--;
index += 1;
index -= 1;
index *= 1;
index /= 1;
index %= 1;
index **= 1;
index <<= 1;
index >>= 1;
index >>>= 1;
index &= 1;
index |= 1;
index ^= 1;
enabled &&= flag;
enabled ||= flag;
enabled ??= flag;
target = 1;
source.prop = 1;
source[0] = 1;
({ renamed } = source);
[first] = items;
const chained = source?.prop?.[0]?.();
const constructed = new Widget(1);
const bare = new Widget();
const genericNew = new Widget<string>(1);
const instantiated = factory<string>("s");
const invoked = factory<string>("s");
const asserted = value as string;
const frozen = { id: 1 } as const;
const checked = value satisfies string;
const present = value!;
const presentCall = value!;
const presentMember = source.prop!;
const chosen = flag ? integer : missing;
const listed = (index++, right);
const sequence = [integer, ...items];
const record = {
  id: 1,
  name: "n",
  3: true,
  [key]: integer,
  shorthand,
  ...source,
  method(input: number) {
    return input;
  },
  async load() {
    return 1;
  },
  *generate() {
    yield 1;
  },
  get label() {
    return "l";
  },
  set label(next: string) {
    void [next];
  },
};

void [
  fallback,
  related,
  signed,
  negated,
  inverted,
  flipped,
  typed,
  discarded,
  removed,
  updated,
  enabled,
  target,
  renamed,
  first,
  chained,
  constructed,
  bare,
  genericNew,
  instantiated,
  invoked,
  asserted,
  frozen,
  checked,
  present,
  presentCall,
  presentMember,
  chosen,
  listed,
  sequence,
  record,
  called,
  built,
  pattern,
  text,
  other,
  hex,
  binary,
  octal,
  bigint,
  fraction,
  empty,
  unset,
  sum,
  bits,
  compared,
  equal,
];
