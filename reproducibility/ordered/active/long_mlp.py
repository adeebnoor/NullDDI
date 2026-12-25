"""Post hoc iteration-limit sensitivity. Same split, seed, early stopping and features."""
from pathlib import Path
import sys,os
src=Path(__file__).resolve().with_name('train.py')
s=src.read_text()
assert s.count('max_iter=60')==1 and s.count("D/'results'")==1
s=s.replace('max_iter=60','max_iter=120').replace("D/'results'","D/'sensitivity120'")
scope={'__name__':'limit','__file__':str(src)}
exec(compile(s,str(src),'exec'),scope)
for i in map(int,sys.argv[1:]):scope['run']('ordered','ddinter',i,'ssp_mlp')
