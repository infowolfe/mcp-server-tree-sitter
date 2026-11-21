// Imports, exports, namespaces, and ambient declarations.
import local, { named, 'odd-name' as oddName } from 'mod' with { type: 'json' };
import * as namespaceImport from 'other';
import 'side-effect';
import type { TypeName } from 'types';
import type * as TypeNamespace from 'types';

const loaded = import('mod');
const url = import.meta.url;

export function read(path: string): string {
  return path;
}

export default read;
export { read as exportedRead };
export { read as remoteRead } from 'mod';
export * from 'mod';
export * as bundled from 'mod';
export type { TypeName } from 'types';

namespace Outer.Inner {
  export const value = 1;
  export function make(name: string): string {
    return name;
  }
  export class Unit {
    name = 'unit';
  }
  export enum Kind {
    Alpha,
    Beta = 1,
    'Gamma' = Kind.Beta,
  }
  export import Local = Outer;
  export type Label = string;
  export interface Entry {
    name: string;
  }
  function ambientSignature(name: string): string;
  function ambientSignature(name: string): string {
    return name;
  }
  void ambientSignature;
}

namespace Legacy {
  export const version = 1;
}

const enum Status {
  Ready = 'ready',
  Done = 'done',
}

declare const sample: { name: string };
declare function declaredIs(value: unknown): value is string;
declare function declaredAsserts(value: unknown): asserts value is string;
declare class DeclaredBox {
  name: string;
  open(): void;
}
declare enum DeclaredKind {
  Alpha,
  Beta = 1,
}
declare namespace Ambient {
  const value: string;
  function read(path: string): string;
}
declare global {
  interface Window {
    appName: string;
  }
}

void local;
void named;
void oddName;
void namespaceImport;
void loaded;
void url;
void sample;
const status = Status.Ready;
void status;
void Legacy.version;
void Outer.Inner.value;
type UsedType = TypeName;
type UsedNamespace = TypeNamespace.TypeName;
void 0 as unknown as UsedType;
void 0 as unknown as UsedNamespace;
