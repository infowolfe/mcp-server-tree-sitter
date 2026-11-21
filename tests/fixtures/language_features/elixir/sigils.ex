# Lowercase sigils interpolate. Each delimiter pair is a quoted form.
~s(content)
~r{content}
~w[content]
~a<content>
~b"content"
~c'content'
~d|content|
~e/content/

~s"line 1
line 2"

~s"hey #{name}!"
~r/hey #{
  name
}/
~w{##{name}#}
~s{this is #{~s{number #{1}}}!}

# Escapes, including an escaped closing delimiter and an escaped interpolation.
~s{_\}_\n_\t_\r_\e_\\_\1_\x3f_\u0065\u0301_}
~s/\#{1}/

# Uppercase sigils do not interpolate. A multi-character name is allowed.
~S"hey #{name}!"
~S"content \" content"
~S{content \} content}
~S/content \/ content/
~MAT"1 2"
~I18N"text"
~A1B2"text"

# Heredoc delimiters.
~s"""
text
with "quotes"
"""

~s'''
text
with 'quotes'
'''

~S"""
text
with "quotes"
"""

# Modifiers are immediate after the closing delimiter.
~r/left|right/i
~r/left|right/iUx
~r/left|right/0
~r/left|right/u8
