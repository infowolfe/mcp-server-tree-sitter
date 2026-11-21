// Edition 2024 let chains (stable since Rust 1.88) and if-let guards (stable since Rust 1.95).
fn both(left: Option<i32>, right: Option<i32>) -> i32 {
    if let Some(first) = left && let Some(second) = right && first == second {
        first
    } else if let Some(first) = left {
        first
    } else {
        0
    }
}

fn guard(value: Option<i32>) -> i32 {
    match value {
        Some(number) if let Some(doubled) = number.checked_mul(2) => doubled,
        other if other.is_some() => 0,
        _ => 0,
    }
}

fn while_chain(mut values: Option<i32>) {
    while let Some(current) = values && current > 0 {
        values = Some(current - 1);
        break;
    }
}
