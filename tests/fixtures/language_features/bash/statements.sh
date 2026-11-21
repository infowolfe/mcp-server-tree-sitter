# Control-flow statements. The grammar treats each of these as its own production.

for name in alpha beta; do
  echo "$name"
done

select choice in alpha beta; do
  echo "$choice"
  break
done

for ((index = 0; index < 3; index++)); do
  echo "$index"
done

for ((index = 0; index < 3; ++index)); {
  echo "$index"
}

while true; do
  echo looping
  break
done

until false; do
  echo once
  break
done

if true; then
  echo yes
elif false; then
  echo no
else
  echo other
fi

case "$name" in
  alpha) echo alpha ;;
  beta) echo beta ;&
  gamma) echo gamma ;;&
  *) echo other
esac

function greet() {
  echo hi
}

report() {
  echo hi
}

ready() {
  if true; then
    echo hi
  fi
}

check() {
  [[ -n $name ]]
}

work() {
  (echo hi)
}

save() { echo hi; } >out

{ echo grouped; }

(echo subshell)

echo left | cat
echo left |& cat
true && false
true || false

! true
! [[ -n $name ]]
! (echo hi)
