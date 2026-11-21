class Base {
  constructor(name) {
    this.name = name;
  }

  greet(name) {
    return name;
  }
}

class Derived extends Base {
  #secret = 1;
  static count = 0;
  static #shared = 0;
  field = 1;
  ["computed"] = 2;
  1 = 3;
  "label" = 4;

  constructor(name) {
    super(name);
    this.#secret = name;
  }

  #hidden(name) {
    return name;
  }

  static describe() {
    return this.count + this.#shared;
  }

  get secret() {
    return this.#secret;
  }

  set secret(value) {
    this.#secret = value;
  }

  *tokens(name) {
    yield name;
    yield* [];
  }

  async load(name) {
    return await name;
  }

  async *stream(name) {
    yield name;
  }

  static {
    this.count = 1;
  }

  hasSecret() {
    const inherited = super.greet(this.name);
    const indexed = super[0];
    return #secret in this && inherited !== indexed && this.#hidden(this.name);
  }
}

const Anonymous = class {
  value = true;
  method() {
    return this;
  }
};

const NamedExpression = class NamedClass extends Base {
  method() {
    return new.target;
  }
};

void new Derived("name");
void new Anonymous();
void new NamedExpression("name");
