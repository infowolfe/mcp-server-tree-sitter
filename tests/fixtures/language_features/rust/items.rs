use std::marker::PhantomData;

pub struct Unit;

#[derive(Clone)]
pub struct Named<T = i32, const N: usize = 4, const M: i32 = -1> {
    pub field: T,
    count: [u8; N],
    _offset: PhantomData<[i32; 0]>,
}

pub struct Tuple(pub i32, PhantomData<()>);

pub struct Bound<T>
where
    T: Clone,
{
    value: T,
}

pub union Word {
    bits: u32,
    signed: i32,
}

pub enum Shape<T: Clone> {
    #[allow(dead_code)]
    Empty,
    Point(T),
    Rect { width: T, height: T },
}

pub enum Code {
    Empty = 0,
    Known = 7,
}

pub struct NotSend {
    _marker: PhantomData<*const u8>,
}

unsafe impl Send for NotSend {}

pub trait Draw: Clone {
    type Item: Clone;
    const ID: i32;

    fn render(&self) -> Self::Item;
    unsafe fn raw(&self, ptr: *const u8);
}

pub trait Methods {
    fn by_value(self);
    fn by_ref(&self);
    fn by_mut(&mut self);
    fn by_lifetime<'a>(&'a self);
    fn by_lifetime_mut<'a>(&'a mut self);
}

#[derive(Clone)]
pub struct Canvas {
    label: String,
}

impl Canvas {
    pub fn consume(self: Box<Self>) -> usize {
        self.label.len()
    }

    fn by_mut_value(mut self) -> Self {
        self.label.push('!');
        self
    }
}

impl Draw for Canvas {
    type Item = String;
    const ID: i32 = 1;

    fn render(&self) -> Self::Item {
        self.label.clone()
    }

    unsafe fn raw(&self, _ptr: *const u8) {}
}

impl<'a, T> Draw for &'a T
where
    T: Draw + 'a,
{
    type Item = T::Item;
    const ID: i32 = 2;

    fn render(&self) -> Self::Item {
        (*self).render()
    }

    unsafe fn raw(&self, _ptr: *const u8) {}
}

pub type Pair = (i32, u8);
pub type Table = [u8; 4];
pub type Slice<'a> = &'a [u8];
pub type RefMut<'a> = &'a mut i32;
pub type Ptr = *const u8;
pub type MutPtr = *mut u8;
pub type Callback = unsafe extern "C" fn(i32) -> i32;
pub type HigherFn = for<'a> fn(&'a i32) -> &'a i32;
pub type Object<'b> = dyn for<'a> Fn(&'a i32) -> i32 + 'b;
pub type Iter = dyn Iterator<Item = i32>;
pub type Alias<T>
where
    T: Clone,
= Vec<T>;
pub type Nested = std::vec::Vec<i32>;
pub type Qualified<T> = <T as Draw>::Item;

pub trait Higher: for<'a> Fn(&'a i32) {}

pub fn abort() -> ! {
    loop {}
}

pub const fn double(value: i32) -> i32 {
    value * 2
}

pub async fn load(flag: bool) -> i32 {
    if flag { 1 } else { 0 }
}

pub unsafe fn peek(ptr: *const i32) -> i32 {
    *ptr
}

pub extern "C" fn exported(value: i32) -> i32 {
    value
}

extern "C" fn bare() {}

pub fn capture<'a, 'b: 'a, T: Clone + ?Sized>(value: &'a T) -> impl Sized + use<'a, T> {
    value
}

pub fn capture_nothing() -> impl Clone + use<> {
    1
}

pub fn tagged<'a>(value: &'a i32) -> impl Sized + 'a {
    value
}

pub fn apply(function: impl Fn(i32) -> i32, value: i32) -> i32 {
    function(value)
}

pub fn higher(callback: impl for<'a> Fn(&'a i32)) {
    callback(&1);
}

pub fn pointer(function: fn(i32) -> i32) -> i32 {
    function(1)
}

pub fn iter_values() -> impl Iterator<Item = i32> {
    std::iter::empty()
}

pub fn collect_ints<I: Iterator<Item = i32>>(iter: I) -> Vec<i32> {
    iter.collect()
}

pub fn qualified<T: Draw>(value: &T) -> <T as Draw>::Item {
    <T as Draw>::render(value)
}

pub fn sized_of() -> usize {
    std::mem::size_of::<u32>()
}

pub fn where_forms<'a, T: 'a, U>()
where
    'a: 'static,
    T: Clone,
    Vec<T>: Clone,
    std::vec::Vec<T>: Clone,
    &'a T: Clone,
    *const T: Sized,
    (T, U): Sized,
    [T; 1]: Sized,
    i32: Copy,
    for<'b> fn(&'b ()): Sized,
{
}

unsafe extern "C" {
    fn printf(fmt: *const i8, ...);
    static mut errno: i32;
}

pub static COUNTER: i32 = 0;
pub static mut MUTABLE: i32 = 0;

pub fn unused_bound(value: Bound<i32>) -> i32 {
    value.value
}
