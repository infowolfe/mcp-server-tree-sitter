<!-- open
var legacy = 1;
-->
function read(obj: { name: string }): string {
  with (obj) {
    return name;
  }
}

type AnyFlow = *;
type MaybeName = ?string;
