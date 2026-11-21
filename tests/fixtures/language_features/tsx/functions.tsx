function plain(input: number): number {
  return input;
}

async function delayed(): Promise<number> {
  return await 1;
}

function* stream(input = 1) {
  yield input;
  yield* stream(input);
}

async function* asyncStream() {
  yield await 1;
}

function isString(value: unknown): value is string {
  return typeof value === "string";
}

function assertString(value: unknown): asserts value is string {}

function assertValue(value: unknown): asserts value {}

function withThis(
  this: void,
  input?: number,
  ...rest: string[]
): void {
  input;
  rest;
}

function defaults(input = 1): number {
  return input;
}

function destructured(
  { id }: { id: number },
  [first]: number[],
): number {
  return id + first;
}

const expression = function named(input: number): number {
  return input;
};

const anonymous = function (input: number): number {
  return input;
};

const generated = function* (input = 1) {
  yield input;
};

const yielded = function* () {
  yield;
};

const arrow = (input: number): number => input;
const single = (input: number) => input;
const identity = input => input;
const block = async (input: number): Promise<number> => {
  return input;
};
const genericArrow = <T,>(input: T): T => input;

function meta(): void {
  const current = new.target;
  current;
}
