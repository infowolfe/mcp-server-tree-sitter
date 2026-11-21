import "side-effect-module" with { type: "json" };
import defaultBinding from "default-module" with { type: "json" };
import * as namespaceBinding from "namespace-module";
import {
  specBinding,
  specAlias as aliasedBinding,
  "string-name" as fromString,
} from "named-module";
import defaultAndNamed, { extraBinding } from "both-module";
import defaultAndStar, * as bothNamespace from "star-module";

const dynamicModule = import("dynamic-module");
const metaUrl = import.meta.url;

export * from "reexport-module";
export * as namespaceExport from "namespace-export-module";
export {
  specBinding as reexportedBinding,
  default as defaultReexport,
} from "clause-module";

const localName = defaultBinding + specBinding;
export { localName, localName as "string-export", aliasedBinding };
export const exportedConst = fromString;
export function exportedFunction(name) {
  return name;
}
export class ExportedClass {}
export default function exportedDefault(name) {
  return name + extraBinding + defaultAndNamed + defaultAndStar + bothNamespace + metaUrl;
}

const awaited = await dynamicModule;

for await (const item of namespaceBinding) {
  item;
}

for (using resource of namespaceBinding) {
  resource;
}

using syncResource = {
  [Symbol.dispose]() {
    return undefined;
  },
};

await using asyncResource = {
  async [Symbol.asyncDispose]() {
    return awaited;
  },
};

void syncResource;
void asyncResource;
