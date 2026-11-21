#!/usr/bin/env rustc
//! Inner line documentation for the crate root.
/*! Inner block documentation for the crate root. */
#![allow(dead_code, unused_imports)]
// Ordinary line comment, not a doc comment.
/* Ordinary block comment, not a doc comment. */

/// Outer line documentation.
/** Outer block documentation. */
#[doc = "attribute value"]
#[derive(Clone, Copy)]
pub struct Flag;

extern crate std as ruststd;

pub use std::vec::Vec;
use std::collections::*;
use std::io::{self, Read as IoRead, Write};
use std::io as stdio;

pub(crate) struct CrateVisible;
pub(self) struct SelfVisible;

mod parent {
    pub struct Sibling;

    pub mod child {
        use super::Sibling;
        use crate::CrateVisible;
        use self::SuperVisible as Local;

        pub(super) struct SuperVisible;
        pub(in crate::parent) struct PathVisible;

        pub fn touch(sibling: &Sibling, visible: &CrateVisible) -> usize {
            let local = Local;
            let _ = (sibling, visible, local);
            sibling_size(sibling)
        }

        fn sibling_size(sibling: &Sibling) -> usize {
            std::mem::size_of_val(sibling)
        }
    }
}

#[must_use]
pub fn kept() -> bool {
    true
}
