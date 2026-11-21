// Expressions, functions, generators, and arrows.
function make<const T>(value: T): T {
  return value;
}

function isString(value: unknown): value is string {
  return typeof value === 'string';
}

function assertString(value: unknown): asserts value is string {
  if (typeof value !== 'string') {
    throw new Error('expected string');
  }
}

function required(value: string | null): string {
  return value!;
}

function tag(text: TemplateStringsArray, value: string): string {
  void text;
  return value;
}

function* letters(): Generator<string> {
  yield 'ada';
}

const generated = function* names(): Generator<string> {
  yield* letters();
};

const invoked = (function named(value: string): string {
  return value;
})('ada');

const identity = (value: string): string => value;
const block = (value: string): string => {
  return value;
};
const single = (value: string) => value;
const asyncSingle = async (value: string) => value;
const genericArrow = <T>(value: T): T => value;

async function load(value: string): Promise<string> {
  const loaded = await Promise.resolve(value);
  return loaded;
}

async function* stream(items: string[]): AsyncGenerator<string> {
  for (const item of items) {
    yield await Promise.resolve(item);
  }
}

function construct(value: string): string {
  const target = new.target;
  if (target) {
    return value;
  }
  return value;
}

const specialized = make<string>;
const called = make<string>('ada');
const unknownValue: unknown = 'ada';
const asserted = <string>unknownValue;
const cast = unknownValue as string;
const satisfied = { name: 'ada' } satisfies { name: string };
const frozen = { name: 'ada' } as const;
const present = required(cast);
const tagged = tag`hello ${'ada'}\n`;
const pattern = /[a-z]+/gi;
const escaped = 'line\n\u0041';
const flags = { yes: true, no: false, empty: null, missing: undefined };

const bag: {
  item?: string;
  values?: string[];
  read?: (name: string) => string;
} = { item: 'ada', values: ['a'] };
const item = bag?.item;
const first = bag?.values?.[0];
const read = bag?.read?.('item');
const member = bag.item;
const indexed = bag['item'];
bag['item'] = 'grace';

const person = 'ada';
const rest = { note: 'kept' };
const made = {
  name: person,
  extra: 1,
  ...rest,
  ['computed']: true,
  method(): string {
    return this.name;
  },
};
const list = [1, ...[2, 3]];
const record: {
  name: string;
  extra: number;
  missing?: string;
  note?: string;
  computed: boolean;
  method(): string;
} = made;
const {
  name: taken,
  missing = 'none',
  extra: nestedExtra,
  ...leftover
} = record;
const [head, second = 0, ...tail] = list;
const { ['computed']: computed } = made;
const label = head > 0 ? 'pos' : 'non';

let cursor = 0;
cursor++;
++cursor;
cursor += 1;
cursor &&= 1;
cursor ||= 1;
cursor ??= 1;
const negated = -cursor;
const positive = +cursor;
const flipped = ~cursor;
const not = !label;
const kind = typeof label;
const nothing = void label;
delete record.missing;
const sequenced = (cursor++, second);
const isPattern = pattern instanceof RegExp;
const hasName = 'name' in made;
const created = new Error(escaped);
const summed = (1 + 2) * 3 ** 2;
const compared = summed >= 0 && summed <= 10 || summed !== 0;
const coalesced = item ?? 'fallback';
const shifted = (cursor << 1) >> 1;
const bits = (cursor & 1) | (cursor ^ 1);

void generated;
void invoked;
void identity;
void block;
void single;
void asyncSingle;
void genericArrow;
void load;
void stream;
void construct;
void specialized;
void called;
void asserted;
void satisfied;
void frozen;
void present;
void tagged;
void flags;
void first;
void read;
void member;
void indexed;
void taken;
void missing;
void nestedExtra;
void leftover;
void tail;
void computed;
void sequenced;
void negated;
void positive;
void flipped;
void not;
void kind;
void nothing;
void isPattern;
void hasName;
void created;
void compared;
void coalesced;
void shifted;
void bits;
void isString(unknownValue);
assertString(cast);
export {};
