import "side-effect";
import defaultValue, { type inlineType, renamed as alias } from "named";
import * as namespace from "star";
import type { Exported as TypeAlias } from "types";
import type * as typeNamespace from "type-star";
import data from "data" with { type: "json" };
import asserted from "asserted" assert { type: "json" };
import required = require("required");
import Alias = Nested.Path;
import Qualified = Nested.Path.Deep;

const local = 1;
type LocalType = number;
type OtherType = string;

export { local as "renamed" };
export type { LocalType };
export { type OtherType as "Other" };
export * from "all";
export * as bundled from "bundled";
export { local as outbound } from "outbound";
export type { TypeAlias as Other } from "types";
export const exported = 1;
export function exportedFunction(): number {
  return 1;
}
export class ExportedClass {}
export abstract class ExportedAbstract {
  abstract run(): void;
}
export interface ExportedInterface {
  id: string;
}
export type ExportedType = number;
export enum ExportedEnum {
  A,
}
export namespace ExportedNamespace {
  export const inner = 1;
}
export default function defaultExport(): number {
  return 1;
}

declare function declared(value: string): void;
declare class DeclaredClass {
  method(): void;
  field: number;
}
declare enum DeclaredEnum {
  A,
}
declare let declaredValue: number;
declare global {
  const globalValue: number;
}
declare module "ambient" {
  export function fromAmbient(): void;
  export as namespace Ambient;
}

namespace Nested.Path {
  export type Id = string;
}

module Named.Module {
  export const value = 1;
}

const meta = import.meta;
const loaded = import("dynamic");
