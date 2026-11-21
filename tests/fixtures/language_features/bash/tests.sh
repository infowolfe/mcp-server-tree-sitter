# Conditional commands and arithmetic expressions.

[ -f "$path" ]
[[ -n $name ]]
[[ $left == "$right" ]]
[[ $name != "$other" ]]
[[ $name =~ ^pat[0-9]+ ]]
[[ $count -eq 1 ]]
[[ $left -gt $right ]]
[[ $"yes" == $"yes" ]]

shopt -s extglob
[[ $name == @(alpha|beta) ]]
case "$name" in
  @(alpha|beta)) echo matched ;;
esac

((name = 1))
((1 + 2 * 3))
((ready ? 1 : 0))
((count++))
((++count))
((-count))
(( (1 + 2) ))
