@decorator
@decorator.member
@decorator()
abstract class Base<T extends string> implements First, Second {
  @decorator
  public value = 1;
  protected hidden = 2;
  private secret = 3;
  readonly fixed = 4;
  static shared = 5;
  declare ambient: number;
  abstract title: string;
  optional?: number;
  definite!: string;
  accessor exposed = 6;
  #hidden = 7;

  constructor(public readonly input: number = 1) {}

  open(): number {
    return this.input;
  }

  static get sharedValue(): number {
    return 1;
  }

  static set sharedValue(next: number) {
    next;
  }

  abstract get heading(): string;

  *items() {
    yield 1;
  }

  async load(): Promise<number> {
    return await 1;
  }

  #privateMethod(): number {
    return this.#hidden;
  }

  [computed](): number {
    return 1;
  }

  optionalMethod?(): void {}

  self(): this {
    return this;
  }

  brand(other: object): boolean {
    return #hidden in other;
  }

  static {
    this.shared = 1;
  }
}

class Child extends Base<string> implements First {
  constructor(input: number) {
    super(input);
  }

  override open(): number {
    return super.open();
  }
}

class Dictionary {
  [key: string]: number;
  value = 1;
}

class Solo implements First {}

const expression = class Local<T> extends Base<T> implements First {};
