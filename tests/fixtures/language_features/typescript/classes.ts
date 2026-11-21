// Classes, heritage, fields, methods, and decorators.
function logged(value: unknown, context: unknown): void {
  void value;
  void context;
}

function loggedFactory(label: string): (value: unknown, context: unknown) => void {
  void label;
  return logged;
}

const decorators = { logged };

interface Marker {
  method(): string;
}

interface HasValue<T> {
  value: T;
}

@logged
@loggedFactory('service')
@(logged)
@decorators.logged
class Service implements Marker {
  @logged
  accessor count = 0;

  @logged
  readonly label = 'service';

  #secret = 1;

  static shared = 2;

  'quoted' = 3;

  [Symbol.toStringTag] = 'Service';

  declare ambient: string;

  constructor(public name: string, private readonly id: number) {
    this.#secret = id;
  }

  static {
    const ready = true;
    void ready;
  }

  @logged
  static create(): Service {
    return new Service('ada', 1);
  }

  get text(): string {
    return this.#secret.toString();
  }

  set text(value: string) {
    this.#secret = value.length;
  }

  #hidden(): string {
    return this.label;
  }

  async load(): Promise<string> {
    return this.#hidden();
  }

  *items(): Generator<string> {
    yield this.label;
  }

  [Symbol.iterator](): Generator<string> {
    return this.items();
  }

  'quotedName'(): string {
    return this.label;
  }

  method(): string {
    return this.name;
  }

  parse(text: string): string;
  parse(text: string, offset: number): string;
  parse(text: string, offset?: number): string {
    return text.slice(offset ?? 0);
  }

  hasSecret(target: object): boolean {
    return #secret in target || #secret in this;
  }
}

class Dictionary {
  [key: string]: string;
  name = 'dictionary';
}

class Base {
  constructor(protected tag: string) {}

  method(): string {
    return this.tag;
  }
}

class Child extends Base implements Marker {
  constructor(protected override tag: string) {
    super(tag);
  }

  override method(): string {
    return super.method();
  }
}

class Holder<T> {
  constructor(readonly value: T) {}
}

class Sub extends Holder<string> implements HasValue<string> {
  constructor() {
    super('ada');
  }
}

abstract class Shape {
  abstract readonly label: string;

  abstract area(): number;

  describe(): string {
    return this.label;
  }
}

const Anonymous = class {
  value = 1;
};

const NamedExpression = class NamedExpression {
  value = 1;
};

void Service;
void Dictionary;
void Child;
void Sub;
void Shape;
void Anonymous;
void NamedExpression;
export {};
