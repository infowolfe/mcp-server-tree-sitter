// Control-flow statements, including empty, labeled, and loop forms.
let cursor = 0;
var legacy = 1;
let assigned!: string;

for (;;) {
  break;
}

for (let index = 0; index < 1; index += 1) {
  cursor = index;
}

for (legacy = 0; legacy < 1; legacy++) {
  cursor = legacy;
}

const keys = { name: 'ada' };
for (const key in keys) {
  cursor = key.length;
}

const values = [1, 2];
outer: for (const value of values) {
  inner: for (const item of [value]) {
    if (item === 1) {
      continue outer;
    }
    break inner;
  }
}

async function consume(items: AsyncIterable<number>): Promise<void> {
  for await (const item of items) {
    cursor = item;
  }
}

while (cursor < 1) {
  cursor++;
}

do {
  cursor--;
} while (cursor > 0);

if (cursor > 0) {
  cursor = 0;
} else if (cursor < 0) {
  cursor = 1;
} else {
  cursor = 2;
}

function classify(value: number): string {
  switch (value) {
    case 0:
      return 'zero';
    case 1:
      break;
    default:
      return 'other';
  }
  return 'done';
}

function fail(message: string): never {
  debugger;
  throw new Error(message);
}

function attempt(message: string): string {
  try {
    if (message === '') {
      fail(message);
    }
    return message;
  } catch (error: unknown) {
    return String(error);
  } finally {
    assigned = message;
  }
}

try {
  const started = true;
  void started;
} catch {
  const ignored = true;
  void ignored;
}

;
classify(cursor);
void attempt('ok');
void assigned;

async function* none(): AsyncGenerator<number> {}
void consume(none());
export {};
