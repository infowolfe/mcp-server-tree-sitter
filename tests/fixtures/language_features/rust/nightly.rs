fn yield_demo() {
    let value = yield 1;
}

fn gen_demo() {
    let value = gen { yield 1; };
}

fn try_demo() {
    let value = try { 1 };
}
