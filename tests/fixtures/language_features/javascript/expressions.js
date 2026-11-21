const keyName = "key";
const shorthand = 1;
const spreadSource = { extra: true };
let index = 0;
let target = 0;
let rebound = 0;
const object = {
  property: 1,
  method(argument) {
    return argument;
  },
};
const list = [0, 1, 2];

const text = "A\n\u0041\x41\u{42}";
const quoted = 'it\'s';
const template = `line\n${text} ${index, target}`;
const pattern = /a\/[0-9]+/gi;
const numbers = [0, 1.5, .5, 1e2, 1.5e-2, 0x10, 0b1010, 0o755, 1_000, 1_000n];

const bag = {
  shorthand,
  key: quoted,
  [keyName]: 2,
  method(name) {
    return name;
  },
  get prop() {
    return true;
  },
  set prop(value) {
    value;
  },
  *gen(name) {
    yield name;
  },
  async delayed(name) {
    return await name;
  },
  ...spreadSource,
};

const copy = [...list, 3, , 4];
const called = object.method(1, ...list);
const tagged = object.method`text ${keyName}`;
const optionalProperty = object?.property;
const optionalIndex = object?.[index];
const optionalCall = object?.method?.(1);
const directOptionalCall = object.method?.(0);
const constructed = new object.method(1);
const constructedBare = new object.method;
const indexed = object[index];
const parenthesized = (target);

object.property = 2;
object[index] = 3;
object.property += 1;
object[index] += 1;
++object.property;
object.property++;
target += 1;
target -= 1;
target *= 1;
target /= 1;
target %= 1;
target **= 1;
target <<= 1;
target >>= 1;
target >>>= 1;
target &= 1;
target ^= 1;
target |= 1;
target &&= 1;
target ||= 1;
target ??= 1;

const logic = !target || (~target && +target - -target);
const compare = target < 1 && target <= 1 && target > 0 && target >= 0;
const equality = target == 1 || target === 1 || target != 0 || target !== 0;
const bits = ((target << 1) >> 1) >>> 0 & 1 ^ 1 | 0;
const special =
  typeof target === "number" &&
  target instanceof Number === false &&
  "property" in object &&
  delete object.property === false;
const nulled = void target ?? null;
const chosen = target ? true : false;
const sequence = (index, target);
index, target;
undefined;
this;

const {
  property: alias,
  shorthand: shorthandAlias,
  missing = 0,
  [keyName]: computedAlias,
  nested: { inner = 1 } = {},
  ...restObject
} = { property: 1, shorthand: 2, nested: { inner: 3 } };

const [head, second = 2, , ...restArray] = [1, , 3, 4];
({ rebound = 1 } = { rebound: 2 });
({ missing: target } = { missing: 5 });
[index] = [6];
[index = 0] = [7];

for (const key in object) {
  void key;
}
for (var legacy in object) {
  void legacy;
}
for (const item of list) {
  void item;
}
for (const { property } of [object]) {
  void property;
}
for (let cursor = 0; cursor < 1; cursor++, index++) {
  void cursor;
}

try {
  throw new Error("fail");
} catch ({ message }) {
  void message;
}

void bag;
void copy;
void called;
void tagged;
void optionalProperty;
void optionalIndex;
void optionalCall;
void directOptionalCall;
void constructed;
void constructedBare;
void indexed;
void parenthesized;
void logic;
void compare;
void equality;
void bits;
void special;
void nulled;
void chosen;
void sequence;
void text;
void pattern;
void numbers;
void alias;
void shorthandAlias;
void missing;
void computedAlias;
void inner;
void restObject;
void head;
void second;
void restArray;
void template;
void quoted;
