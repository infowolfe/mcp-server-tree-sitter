mod path {
    macro_rules! macro_name {
        ($value:expr) => {
            $value
        };
    }
    pub(crate) use macro_name;
}

macro_rules! cover {
    ($id:ident) => {
        $id
    };
    ($e:expr) => {
        $e
    };
    ($e:expr_2021) => {
        $e
    };
    ($t:ty) => {
        $t
    };
    ($($item:item)*) => {
        $($item)*
    };
    ($l:lifetime) => {
        $l
    };
    ($lit:literal) => {
        $lit
    };
    ($m:meta) => {
        $m
    };
    ($p:pat) => {
        $p
    };
    ($p:pat_param) => {
        $p
    };
    ($p:path) => {
        $p
    };
    ($s:stmt) => {
        $s
    };
    ($t:tt) => {
        $t
    };
    ($v:vis) => {
        $v
    };
    ($b:block) => {
        $b
    };
    ($($x:expr),* $(,)?) => {
        vec![$($x),*]
    };
    ($($name:ident),+) => {
        stringify!($($name)+)
    };
    ($(optional: $e:expr)?) => {
        $($e)?
    };
    ({ $($token:tt)* }) => {
        $($token)*
    };
}

macro_rules! brackets {
    [$value:expr] => {
        $value
    };
}

macro_rules! accept_items {
    ($($item:item)*) => {
        $($item)*
    };
}

accept_items! {
    fn hidden() {}
}

fn invoke() {
    let value = cover!(1);
    let listed = brackets![value];
    let _ = path::macro_name!(listed);
    let _ = stringify!(value);
}
