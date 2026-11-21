module Literals exposing (..)

-- line comment before a declaration

numbers =
    [ 0, 42, -7, 1.5, 2.0e10, 3e-4, 0xFF, 0x0a, -0x10 ]

plain =
    "hello"

escaped =
    "hello\n\r\t\"\'\\"

unicode =
    "\u{0041}"

invalid =
    "bad\q"

invalidUnicode =
    "bad\u{ZZ}"

emptyString =
    ""

multi =
    """hello
world"""

multiEmpty =
    """"""

multiEsc =
    """line\nmore\q"""

charPlain =
    'a'

charEsc =
    '\n'

charQuote =
    '\''

charInvalid =
    '\q'

charUnicode =
    '\u{0041}'

kept =
    -- trailing line comment
    1

blocked =
    {- block comment -}
    1
