struct Point {
    x: i32,
    y: i32,
}

struct Slot<T> {
    value: T,
}

fn identity<T>(value: T) -> T {
    value
}

fn expressions() -> i32 {
    let mut value = 1i32;
    let other = 2i32;
    ;
    // statement comment
    /* block statement comment */

    value = other;
    value += 1;
    value -= 1;
    value *= 1;
    value /= 1;
    value %= 2;
    value &= 3;
    value |= 4;
    value ^= 1;
    value <<= 1;
    value >>= 1;

    let sum = value + other - 1 * 2 / 2 % 2;
    let bits = value & other | value ^ other << 1 >> 1;
    let flags = value == other && value != 0 || value < 9 && value <= 9 && value > 0 && value >= 0;
    let flipped = !value;
    let negated = -value;
    let cast = value as u8;
    let indexed = [1i32, 2, 3][0];
    let repeated = [0i32; 4];
    let empty: [i32; 0] = [];
    let grouped = (value + other) * 1;
    let pair = (value, other);
    let single = (value,);
    let unit: () = ();
    let first = pair.0;
    let range = 1..10;
    let inclusive = 1..=10;
    let open = 1..;
    let until = ..10;
    let full = ..;
    let called = identity(value);
    let turbofish_call = identity::<i32>(value);
    let sized = std::mem::size_of::<u32>();
    let text = format!("line\n\t\u{41}\x42 {}", r#"raw"#);
    let bytes = b"byte\n";
    let cstr = c"cstr";
    let raw_byte = br#"byte"#;
    let raw_c = cr#"c"#;
    let character = 'a';
    let byte_char = b'z';
    let escaped_char = '\n';
    let float = 1.5f32;
    let scientific = 1.0e2;
    let hex = 0xFF_u8;
    let binary = 0b1010_i32;
    let octal = 0o77_u16;
    let big = 1_000usize;
    let flag = true;
    let off = false;
    let block_value = {
        let inner = 3;
        inner
    };
    let unsafe_value = unsafe { value };
    let _async_value = async { 1 };
    let _moved = async move { other };
    let constant = const { 1 + 2 };
    let closure = |left: i32, right: i32| left + right;
    let typed = |item: i32| -> i32 { item };
    let moving = move |item: i32| item;
    let chosen = if value > 0 { value } else { 0 };
    let matched = match value {
        0 => 1,
        _ => 2,
    };
    let point = Point { x: 1, y: 2 };
    let x = 3;
    let updated = Point { x, y: 4, ..point };
    let slot = Slot::<i32> { value: 1 };
    let parsed: Result<i32, std::num::ParseIntError> = text.parse::<i32>();
    let listed = vec![1, 2, 3];
    println!("hello {value}");

    {
        let shared = &value;
        let copied = *shared;
        let _ = copied;
    }
    {
        let exclusive = &mut value;
        *exclusive += 1;
    }
    {
        let raw_shared = &raw const value;
        let raw_exclusive = &raw mut value;
        let _ = (raw_shared, raw_exclusive);
    }

    let labeled = 'outer: loop {
        let mut ready = flags;
        'inner: while ready {
            if value > 10 {
                break 'outer value;
            } else if value < 0 {
                continue 'inner;
            } else {
                ready = false;
                break;
            }
        }
        continue;
    };

    for (index, item) in [1, 2, 3].into_iter().enumerate() {
        if index == 0 {
            continue;
        }
        let _ = item;
    }

    let _ = (
        sum, bits, flipped, negated, cast, indexed, repeated, empty, grouped, single, unit, first,
        range, inclusive, open, until, full, called, turbofish_call, sized, bytes, cstr, raw_byte,
        raw_c, character, byte_char, escaped_char, float, scientific, hex, binary, octal, big, flag,
        off, block_value, unsafe_value, constant, closure, typed, moving, chosen, matched, updated,
        slot, parsed, listed, labeled,
    );
    value
}

fn fallible(flag: bool) -> Option<i32> {
    if flag {
        return Some(1);
    }
    let value = Some(2)?;
    Some(value)
}

fn bare_return(flag: bool) {
    if flag {
        return;
    }
}

async fn wait() -> i32 {
    async { 1 }.await
}

fn early_exit() -> i32 {
    fallible(true).unwrap_or(0)
}
