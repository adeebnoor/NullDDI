#!/usr/bin/env bash
# Rebuild the ordered research analysis. Use a fresh working copy for each run.
set -euo pipefail
if [ "$#" -ne 3 ]; then echo "usage: bash run.sh RELEASE_DIRECTORY UNPACKED_REPLAY_KIT DDINTER_DIRECTORY";exit 2;fi
base="$(cd "$(dirname "$0")" && pwd)"
a="$base/active"
for dir in cache check results summaries sensitivity120; do
  if [ -e "$a/$dir" ]; then echo "Use a clean working directory. Existing $dir detected."; exit 1;fi
done
export PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
unset PYTHONOPTIMIZE SAMPLE_CACHE
g++ -O3 -fPIC -shared "$a/binary.cpp" -o "$a/binary.so"
for mode in pk ddinter;do
 python "$a/prepare.py" "$@" ordered "$mode"
 PYTHONHASHSEED=1 SAMPLE_CACHE=check python "$a/prepare.py" "$@" ordered "$mode"
done
python "$a/checksplits.py"
for mode in pk ddinter;do
 python "$a/fit_jobs.py" "$mode" validation 1
 if [ "$mode" = pk ];then
  python "$a/fit_jobs.py" pk main 1
  python "$a/fit_jobs.py" pk folds 1
 else
  python "$a/train.py" ordered ddinter 0 gboost 4
  python "$a/compact_jobs.py" ddinter 1
  for i in 0 1 2 3 4;do
   python "$a/train.py" ordered ddinter "$i" logreg 2
   python "$a/train.py" ordered ddinter "$i" ssp_mlp 2
  done
 fi
 python "$a/train.py" ordered "$mode" 0 strict0 255
done
python "$a/long_mlp.py" 0 1 2 3 4
python "$a/validate.py"
python "$a/aggregate.py"
python "$base/compare.py" "$a/summaries"
