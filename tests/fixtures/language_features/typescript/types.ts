// Type-level syntax that is legal in a TypeScript program.
type Id<T extends string = 'id'> = T;
declare const unique: unique symbol;

declare module 'mod' {
  export interface Box {
    value: string;
  }
}

interface Marker {
  ok: true;
}

namespace Nested {
  export interface Name {
    label: string;
  }
}

interface Pair<T> {
  left: T;
  right: T;
}

interface Box<T extends string = 'box'> {
  value: T;
  self(): this;
}

interface NamedBox<T extends string = 'box'> extends Marker, Nested.Name, Box<T>, Pair<T> {
  label: T;
  method?(input: number): void;
}

type CallShape = {
  (input: string): number;
  new (input: string): CallShape;
  readonly id?: string;
  method?(input: number): void;
};

type IndexShape = {
  [key: string]: string;
};

type BoxRecord = { name: string; value: number };
type Opt = { [K in keyof BoxRecord]?: BoxRecord[K] };
type Added = { [K in keyof BoxRecord]+?: BoxRecord[K] };
type Removed = { [K in keyof BoxRecord]-?: BoxRecord[K] };
type MinusReadonly = { -readonly [K in keyof BoxRecord as `get${K}`]: BoxRecord[K] };
type PlusReadonly = { +readonly [K in keyof BoxRecord]: BoxRecord[K] };

type Literals = 'a' | 1 | -1 | true | false | null | undefined;
type LeadingUnion =
  | string
  | number;
type LeadingIntersection =
  & { name: string }
  & { id: number };
type Items = readonly string[];
type NamedTuple = readonly [name: string, age?: number];
type ElementFlags = [string?, ...boolean[]];
type Parenthesized = (string | number);
type Identity = <T>(value: T) => T;
type Predicate = (value: unknown) => value is string;
type Assertion = (value: unknown) => asserts value;
type AssertionIs = (value: unknown) => asserts value is string;
type Constructor = abstract new <T extends string>(value: T) => Box<T>;

declare const sample: { name: string };
type Sample = typeof sample;
type SampleName = typeof sample.name;
type Imported = typeof import('mod').Box;
type ImportedValue = import('mod').Box;
type Keys = keyof Box<string>;
type Looked = Box<string>['value'];
namespace Outer {
  export namespace Middle {
    export interface Inner {
      value: string;
    }
  }
}
type DeepName = Outer.Middle.Inner;
type Greeting<S extends string> = S extends `hello ${infer Name extends string}` ? Name : never;
type PlainTemplate = `id-${string}`;
type Predefined =
  | any
  | number
  | boolean
  | string
  | symbol
  | void
  | unknown
  | never
  | object;

void unique;
void 0 as unknown as Id<string>;
void 0 as unknown as NamedBox;
void 0 as unknown as CallShape;
void 0 as unknown as IndexShape;
void 0 as unknown as Opt;
void 0 as unknown as Added;
void 0 as unknown as Removed;
void 0 as unknown as MinusReadonly;
void 0 as unknown as PlusReadonly;
void 0 as unknown as Literals;
void 0 as unknown as LeadingUnion;
void 0 as unknown as LeadingIntersection;
void 0 as unknown as Items;
void 0 as unknown as NamedTuple;
void 0 as unknown as ElementFlags;
void 0 as unknown as Parenthesized;
void 0 as unknown as Identity;
void 0 as unknown as Predicate;
void 0 as unknown as Assertion;
void 0 as unknown as AssertionIs;
void 0 as unknown as Constructor;
void 0 as unknown as Sample;
void 0 as unknown as SampleName;
void 0 as unknown as Imported;
void 0 as unknown as ImportedValue;
void 0 as unknown as Keys;
void 0 as unknown as Looked;
void 0 as unknown as DeepName;
void 0 as unknown as Greeting<string>;
void 0 as unknown as PlainTemplate;
void 0 as unknown as Predefined;
