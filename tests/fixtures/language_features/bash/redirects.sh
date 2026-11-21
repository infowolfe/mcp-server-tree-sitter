# File redirects, heredocs, and herestrings.

echo hi >out
echo hi >>out
echo hi 2>err
echo hi &>both
echo hi &>>both
echo hi >|out
cat <in
cat <&3
exec 3>&1
exec 3>&-
>out

cat <<EOF
hello $name $(echo nested)
EOF

cat <<'EOF'
hello $name
EOF

cat <<-EOF
	hello
EOF

cat <<EOF | cat
hello
EOF

cat <<EOF && true
hello
EOF

cat 2<<EOF
hello
EOF

while read -r line; do
  echo "$line"
done <<< data

if true; then
  echo hi
fi <<< data

cat <<< hello
3<<<hello
