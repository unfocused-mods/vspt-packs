#!/bin/bash
# commit.sh <batch id> "<message>": stage the batch's sheets and built maps by file, commit in the pack repo.
cd /d/vspt-packs/conquest || exit 1
files=""
missing=0
for t in $(tr -d '\r' < "/d/vspt-packs/_briefs/lists/$1.txt" | grep -v '^#' | grep -v '^$'); do
  for f in "materials/src/game/$t.mat" "pack/textures/game/${t}_n.png" "pack/textures/game/${t}_m.png"; do
    if [ -f "$f" ]; then files="$files $f"; else echo "MISSING $f"; missing=1; fi
  done
  [ -f "pack/textures/game/$t.tracedalbedo.png" ] && files="$files pack/textures/game/$t.tracedalbedo.png"
  [ -f "pack/textures/game/$t.material.json" ] && files="$files pack/textures/game/$t.material.json"
done
[ -n "$files" ] && git add $files 2>/dev/null
git -c user.name="Chris Johnstone" -c user.email="chris@johnstone.net" commit -q -m "$2" 2>&1 | grep -v "^warning"
git log --oneline -1
exit $missing
