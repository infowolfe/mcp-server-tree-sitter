// Control-flow statements.
const mapping: Record<string, number> = { key: 1, name: 2 };
const rows: Array<{ label: string }> = [{ label: "item" }];
const left = 1;
const right = 1;
const readyFlag = true;
const step = 1;
const stop = 1;
var cursor = 0,
  total = 1;
let armed!: boolean;
const limit = 1;
armed = true;

if (armed) {
  void [cursor];
} else if (total) {
  void [total];
} else {
  void [limit];
}

switch (cursor) {
  case 0:
    break;
  case total + 1:
    void [cursor];
    break;
  default:
    break;
}

for (let position = 0; position < limit; position++) {
  void [position];
}

for (;;) {
  break;
}

for (cursor = 0; cursor < limit; cursor++) {
  continue;
}

for (; cursor < limit; ) {
  break;
}

function touch(value: number): number {
  return value;
}

for (touch(left), right; readyFlag; touch(step), stop) {
  void [touch(left), right, step, stop];
}

for (const key in mapping) {
  void [key];
}

for (const item of rows) {
  void [item];
}

for (const { label } of rows) {
  void [label];
}

async function consume(): Promise<void> {
  for await (const item of rows) {
    void [item];
  }
}

while (armed) {
  break;
}

do {
  void [cursor];
} while (armed);

loop: for (;;) {
  if (armed) {
    break loop;
  }
  continue loop;
}

label: {
  break label;
}

try {
  void [cursor];
} catch (error: unknown) {
  void [error];
} finally {
  void [total];
}

try {
  void [cursor];
} catch {
  void [total];
}

try {
  void [cursor];
} catch ({ message }) {
  void [message];
}

try {
  void [cursor];
} finally {
  void [total];
}

export function fail(): never {
  throw new Error("failed");
}

export function answer(): number {
  return 1;
}

export function blank(): void {
  return;
}

void consume();
answer();
blank();
if (limit < 0) {
  fail();
}
// biome-ignore lint/suspicious/noDebugger: grammar corpus requires a debugger_statement node
debugger; // pi-lens-ignore: debugger-statement -- grammar corpus requires this node

/* empty statement */
;
