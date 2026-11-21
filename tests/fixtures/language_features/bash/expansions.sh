# Words, quoted strings, and expansions.

echo "double quoted"
echo 'raw string'
echo $'line\n'
joined=$left$right
echo pre$name
echo {1..3}
echo $((1 + 2))
echo $[1 + 2]
echo $(echo nested)
echo `echo nested`
echo <(echo left)
diff <(echo left) >(cat)
contents=$(< file)
echo "hello $name $((1 + 2)) $(echo nested)"
echo ${name}
echo ${!name}
echo ${#name}
echo ${name:-fallback}
echo ${name:=fallback}
echo ${name:+set}
echo ${name:?missing}
echo ${name#pat*}
echo ${name##pat*}
echo ${name%suffix}
echo ${name%%suffix}
echo ${name/old/new}
echo ${name//old/new}
echo ${name:1:2}
echo ${name^^}
echo ${name,,}
echo ${name@Q}
echo "$?" "$!" "$#" "$*" "$@" "$-" "$$" "$_"
echo 42
echo -7
echo 0x1f
echo 16#ff
echo 2#${bits}
message=$"hello"
