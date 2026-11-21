// Type-level syntax. Flow-only forms (`*`, `?Type`, `{| |}`) are omitted.
declare namespace Namespace {
  type Inner<T> = T;
}
interface Container {
  field: string;
}
declare const container: { member: string };
declare const table: { key: string; 0: number };
declare function factory<T>(): T;

export function freeze<const T extends string = "id">(value: T): T {
  return value;
}
export type Box<T> = T[];
export type Wrapped = (string | number) & { tag: "box" };
export type Qualified = Namespace.Inner<string>;
export type Lit = "a" | 1 | true | false | null | undefined;
export type Neg = -1;
export type Brand = unique symbol;
export type Key = keyof Container;
export type Looked = Container["field"];
export type FromIndex = typeof table["key"];
export type FromNumber = typeof table[0];
export type FromMember = typeof container.member;
export type FromInst = typeof factory<string>;
export type Predicate = (value: unknown) => value is string;
export type Assertion = (value: unknown) => asserts value;
export type AssertionIs = (value: unknown) => asserts value is string;
export type Ctor = abstract new <T>(value: T) => T;
export type PlainCtor = new (value: string) => object;
export type Fn = <T extends string>(value: T) => T;
export type Parts<S extends string> = S extends `${infer Head}-${infer Tail}`
  ? [Head, Tail]
  : S;
export type Extracted<T> = T extends infer R extends string ? R : never;
export type Row = [name: string, age?: number, ...boolean[]];
export type NamedRest = [...flags: boolean[]];
export type OptionalElement = [string?];
export type FrozenList = readonly string[];
export type FrozenPair = readonly [string, number];
export type RequiredMapped<U> = { [K in keyof U]-?: U[K] };
export type OptionalMapped<U> = { [K in keyof U]?: U[K] };
export type AddedOptional<U> = { [K in keyof U]+?: U[K] };
export type ReadonlyMapped<U> = { +readonly [K in keyof U]: U[K] };
export type MutableMapped<U> = {
  -readonly [K in keyof U as `key_${K & string}`]: U[K];
};
export type Table = {
  [key: string]: number;
  [index: number]: number;
};
export type Props = {
  readonly id?: string;
  name: string;
  handle(input: string): void;
  new (input: string): Props;
  (input: string): void;
};
export type Leading = | string | number;

export interface Service<T extends string = string>
  extends Namespace.Inner<T>,
    Box<T> {
  (input: string): T;
  readonly id?: T;
  name: string;
  handle(input: string): void;
}

export enum Color {
  Red,
  Green = 1,
  Blue = "blue",
  ["Computed"] = 2,
}

export const enum Direction {
  Up,
  Down = Up,
}

freeze("id");
