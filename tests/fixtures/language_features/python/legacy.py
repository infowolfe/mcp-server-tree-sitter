# Python 2 statements. The grammar still exposes these nodes, and no Python 3
# spelling produces them. print_statement, chevron, and exec_statement, including
# the exec code field, are covered here and nowhere else.
print value, other
print >> stream, value,
exec "pass"
exec code in globs, locs
