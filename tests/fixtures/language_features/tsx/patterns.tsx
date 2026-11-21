const {
  id = 1,
  name: label = "n",
  shorthand,
  [key]: computed,
  ...rest
} = source;

const [first = 1, , third, ...tail] = items;

const {
  nested: { inner = 1 },
} = source;

function take({ id }: { id: number }, [first = 1]: number[]): number {
  return id + first;
}
