d=$(mktemp -d); cd $d; git init -q; git config user.name t; git config user.email t@example.com
echo a>a; echo b>b; git add -A; git commit -qm s; echo A>a; echo B>b; echo n>new; echo m>mine
git stash push -q -- a; echo "one file: a=$(cat a) b=$(cat b) new=$(ls new)"; git stash pop -q
git stash push -q -u -- new; echo "new file: a=$(cat a) new exists: $(ls new 2>/dev/null || echo no) mine=$(ls mine)"; git stash pop -q; ls | xargs
git stash push -q -u; git show 'stash@{0}^3:mine'; git stash list
