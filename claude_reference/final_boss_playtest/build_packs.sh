#!/bin/bash
# usage: build_packs.sh TAG (e.g. 261207a): playtest roms of every boss at levels 35, 40 and 45, zipped by level
# SP: the scratchpad with fb/ (a checkout of final-boss), rom/vanilla.smc and debugseed/ (a copy of this directory); it changes with the container
SP=${SP:?set SP to the scratchpad}; TAG=$1; OUT=$SP/packs/$TAG; rm -rf $OUT; mkdir -p $OUT; cd $SP/fb
for lv in 35 40 45; do
  flags=$(sed "s/-stl 45/-stl $lv/" $SP/debugseed/flags_playtest.txt)
  for group in "ultimaro uncleulty grampaluma" "kingpug czardragon juggernaut" "negarapa atmorpheus darkunicorn" "stareater reactorex kijin" "number060 ctrlaltdel ziegfried" "kefka"; do
    for b in $group; do python3 $SP/debugseed/uc_playtest_seed.py -i ../rom/vanilla.smc -o $OUT/final_boss_${TAG}_lv${lv}_$b.smc -s fbplaytest $flags -fb $b > $OUT/build_${lv}_$b.log 2>&1 & done; wait
  done
  for b in atmorpheus juggernaut kingpug; do python3 $SP/debugseed/uc_playtest_seed.py -i ../rom/vanilla.smc -o $OUT/final_boss_${TAG}_lv${lv}_${b}_hard.smc -s fbplaytest $flags -fb $b -fbhm > $OUT/build_${lv}_${b}_hard.log 2>&1 & done; wait
done
cd $OUT; python3 - "$TAG" <<'PY'
import zipfile, glob, sys
tag = sys.argv[1]
for lv in (35, 40, 45):
    fs = sorted(glob.glob('final_boss_%s_lv%d_*.smc' % (tag, lv))); ext = [f for f in fs if 'darkunicorn' in f or 'stareater' in f or 'reactorex' in f or 'kijin' in f or 'number060' in f or 'ctrlaltdel' in f or 'ziegfried' in f]; ref = [f for f in fs if f.endswith('_kefka.smc')]; main = [f for f in fs if f not in ext]; ext += ref   # (final kefka himself, for reference, is in both)
    for name, files in (('final_boss_%s_lv%d.zip' % (tag, lv), main), ('final_boss_extended_%s_lv%d.zip' % (tag, lv), ext)):
        with zipfile.ZipFile(name, 'w', zipfile.ZIP_DEFLATED) as z:
            for f in files: z.write(f)
        print(name, len(files))
PY
grep -L Hash build_*.log | head
