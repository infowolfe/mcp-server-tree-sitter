function greet(name) {
  return name;
}

async function greetLater(name) {
  return await name;
}

function* greetAll(name) {
  yield name;
  yield* [];
}

async function* greetStream(name) {
  await name;
  yield name;
}

const anonymousFunction = function (name) {
  return name;
};

const namedFunction = function named(name) {
  return new.target ? name : name;
};

const anonymousGenerator = function* (name) {
  yield name;
};

const namedGenerator = function* namedGen(name) {
  yield name;
};

const asyncGenerator = async function* (name) {
  yield await name;
};

const identity = (name) => name;
const singleParameter = name => name;
const asyncIdentity = async (name) => await name;
const blockArrow = (name) => {
  return name;
};

function destructured(
  { label: alias = "label", ...restObject } = {},
  [head, tail = 0, ...restArray] = [],
) {
  return { alias, restObject, head, tail, restArray };
}

greet(anonymousFunction);
greetLater(namedFunction);
greetAll(anonymousGenerator);
greetStream(namedGenerator);
asyncGenerator(identity);
singleParameter(asyncIdentity);
blockArrow(destructured);
