struct Person {
    name: &'static str,
    age: u8,
}

enum Choice {
    Empty,
    Pair(i32, i32),
    Named { left: i32, right: i32 },
}

macro_rules! zero_pat {
    () => {
        0
    };
}

fn destructure([first, second]: [i32; 2], (left, right): (i32, i32), &shared: &i32) -> i32 {
    first + second + left + right + shared
}

fn patterns() {
    let value = 4;
    match value {
        -1 => {}
        0 | 1 | 2 => {}
        n @ 3..=5 => {
            let _ = n;
        }
        6..8 => {}
        ..0 => {}
        ..=10 => {}
        zero_pat!() => {}
        other if other > 0 => {}
        _ => {}
    }

    let float = 1.5;
    match float {
        -2.5 => {}
        1.0..=2.0 => {}
        _ => {}
    }

    let letter = 'b';
    match letter {
        'a'..='z' => {}
        _ => {}
    }

    let word = "ada";
    match word {
        "ada" | "grace" => {}
        _ => {}
    }

    let flag = true;
    match flag {
        true => {}
        false => {}
    }

    let person = Person { name: "ada", age: 1 };
    match person {
        Person {
            name,
            age: years,
            ..
        } => {
            let _ = (name, years);
        }
    }

    match Choice::Pair(1, 2) {
        Choice::Empty => {}
        Choice::Pair(mut left, ref right) => {
            left += *right;
        }
        Choice::Named {
            left: ref mut slot,
            right: _,
        } => {
            *slot += 1;
        }
    }

    let items = [1, 2, 3, 4];
    match items {
        [first, .., last] => {
            let _ = (first, last);
        }
    }
    let wide = [0, 1, 2];
    match wide {
        [..] => {}
    }

    let pair = (1, 2);
    match pair {
        (left, right) => {
            let _ = (left, right);
        }
    }

    let shared = &1;
    match shared {
        &copied => {
            let _ = copied;
        }
    }
    let mut owned = 1;
    match &mut owned {
        &mut copied => {
            let _ = copied;
        }
    }

    let ref borrowed = 1;
    let (mut left, right) = (1, 2);
    let _ = (borrowed, left, right);

    let Some(found) = Some(1) else {
        return;
    };
    let _ = found;

    if let Some(inner) = Some(1) {
        let _ = inner;
    }
    while let Some(inner) = None::<i32> {
        let _ = inner;
    }
    match None::<i32> {
        None::<i32> => {}
        Some(inner) => {
            let _ = inner;
        }
    }

    let _ = destructure([1, 2], (3, 4), &5);
}
