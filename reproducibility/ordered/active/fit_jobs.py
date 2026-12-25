from pathlib import Path
import multiprocessing as mp,sys,time,json
from train import run
mode,config,n=sys.argv[1:]
tasks=[]
if config=='validation':
 tasks=[('ordered',mode,0,'gboost',255),('ordered',mode,0,'gboost',2)]
elif config=='main':
 tasks=[('ordered',mode,s,t,2) for s in range(5) for t in ('logreg','ssp_mlp','gboost') if s or t!='gboost']
elif config=='folds':
 tasks=[('ordered',mode,s,t+str(i),2) for s in range(5) for i in range(5) for t in ('pair','cold')]
elif config=='verify-fold':tasks=[('ordered',mode,0,'strict0',255)]
elif config=='original':
 tasks=[('original',mode,s,t,2) for s in range(5) for t in ('logreg','ssp_mlp','gboost')]
assert tasks
def job(x):
 try:
  if config=="folds":
   from holdout import fitfold
   fitfold(*x)
  else:run(*x)
 except Exception:
  import traceback
  traceback.print_exc()
  raise
if __name__=='__main__':
 with mp.get_context('fork').Pool(int(n),maxtasksperchild=1) as pool:
  list(pool.imap_unordered(job,tasks))
 print('finished',mode,config)
