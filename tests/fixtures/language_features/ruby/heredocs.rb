# Heredoc bodies are extras attached to the statement that opens them.

name = "hello"
text = <<MARK
hello\n#{name}
MARK
indented = <<~INDENTED
  hello
INDENTED
quoted = <<'PLAIN'
hello
PLAIN
next_one = text
