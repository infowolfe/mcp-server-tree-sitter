#!/usr/bin/env swift
// Line comments are their own node, including this one.
/* Multiline comments nest /* like this */ and then close. */

let integer = 1_000
let hex = 0xFF
let octal = 0o77
let binary = 0b1010
let real = 1.5
let realExponent = 1e10
let hexReal = 0x1.0p4
let flag = true
let other = false
let missing: Int? = nil
let line = "hello\n\u{1F600}"
let prose = """
hello \(integer)
still text
"""
let raw = #"hello \#(integer) world"#
let rawHashes = ##"hello \##(integer) again"##
let word = /[a-z]+/
let extended = #/a\/b/#
let multiRegex = #/
  [a-z]+
/#
let fileName = #file
let fileID = #fileID
let filePath = #filePath
let lineNo = #line
let columnNo = #column
let functionName = #function
let imageHandle = #dsohandle
let color = #colorLiteral(red: 1.0, green: 0.0, blue: 0.0, alpha: 1.0)
let image = #imageLiteral(resourceName: "icon")
let fileLit = #fileLiteral(resourceName: "data")
