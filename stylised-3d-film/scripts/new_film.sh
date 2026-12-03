#!/bin/zsh
# new_film.sh SLUG  ->  ~/SLUG-film with the stylised-3d-film pipeline laid out like the proven Gangasagar project
# (cast/, cast/kit/, world/, world/props/, world/tests/, anim/, anim3d/, anim3d/shots/, colab/, frames/, audio/) and every
# hard-coded /Users/hemendra/gangasagar-short path rewritten to the new root.
set -e
SK=${0:A:h}; SLUG=${1:?usage: new_film.sh SLUG}; R=~/$SLUG-film
mkdir -p $R/{cast/kit,cast/out,world/props,world/tests,world/out,anim,anim3d/shots,anim3d/stills,anim3d/blend,colab,frames,audio,endcard}
cp $SK/cast/kit/*.py $R/cast/kit/
cp $SK/cast/cast_stylised.py $R/cast/gs_cast.py; cp $SK/cast/cast_look.py $R/cast/gs_look.py
cp $SK/cast/cast_sheet.py $R/cast/gs_sheet.py; cp $SK/cast/cast_compose.py $R/cast/gs_compose.py
cp $SK/world/wkit.py $SK/world/env.py $R/world/; cp $SK/world/key_stills.py $SK/world/look_shore.py $R/world/tests/
cp $SK/anim/shotlib.py $SK/anim/retarget.py $SK/anim/rerender.sh $R/anim3d/; cp $SK/anim/animatic_greybox.py $R/anim/animatic.py
cp $SK/colab/*.sh $R/colab/
cp $SK/../references/prop_builder_brief.md $R/world/BRIEF.md; cp $SK/../references/shot_builder_brief.md $R/anim3d/SHOT_BRIEF.md
grep -rl "/Users/hemendra/gangasagar-short" $R | while read f; do sed -i '' "s|/Users/hemendra/gangasagar-short|$R|g; s|~/gangasagar-short|$R|g" "$f"; done
grep -rl "gangasagar-short" $R | while read f; do sed -i '' "s|gangasagar-short|$SLUG-film|g" "$f"; done
chmod +x $R/colab/*.sh $R/anim3d/rerender.sh
echo "new film at $R  (next: write STORYBOARD.md, adapt anim/animatic.py shots, edit cast/gs_cast.py BUILDERS)"
