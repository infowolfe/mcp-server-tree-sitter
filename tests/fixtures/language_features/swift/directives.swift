#if os(macOS)
let platform = 1
#elseif arch(x86_64)
let platform = 2
#elseif canImport(Foundation)
let platform = 3
#else
let platform = 4
#endif
#error("broken")
#warning("careful")
#sourceLocation(file: "Feature.swift", line: 1)

import Foundation
import struct Foundation.Date
import func Foundation.print
import class Foundation.NSObject
import enum Foundation.ComparisonResult
import protocol Foundation.Equatable
import typealias Foundation.TimeInterval
import var Foundation.pi
import let Foundation.something
