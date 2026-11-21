# Commands, declarations, and assignments.

echo hello world
NAME=value echo "$NAME"
>out echo redirected
time (echo hi)
echo $

name=value
name+=more
name=
left=1 right=2;
items=(one two "$name")
items[0]=one
echo "${items[index + 1]}"

declare -r name=value
typeset -i count=1
export PATH
readonly count=1
unset name
unsetenv NAME

scope() {
  local count=1
}
