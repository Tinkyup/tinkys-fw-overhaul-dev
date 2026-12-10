cd /home/claude || exit 1
git add out143/04007EF01F8AE000/README.md release/changelog_1.9.9e.md p1rec/run_pkg175.sh p1rec/publish199e.sh && git commit -q -m "v1.9.9e: version, player notes" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
for i in 1 2 3 4; do git push -u origin claude/zen-rubin-6lsua1 && break; sleep $((i*5)); done
H=$(git rev-parse HEAD); echo HEAD $H
gh release create v1.9.9e "/home/claude/deliver195/Tinkys FW Overhaul v1.9.9e.zip" --target $H --title "Tinky's FW Overhaul 1.9.9e" --notes-file /home/claude/release/changelog_1.9.9e.md && gh release view v1.9.9e --json url,assets -q '.url, [.assets[] | .name + " " + (.size|tostring)]'
