"""Restore exact historical NullDDI inputs from an authorized local or HTTPS snapshot ZIP.
Never refresh these files from a live terminology endpoint. Never extract arbitrary members.
"""
import argparse,hashlib,io,os,shutil,tempfile,urllib.request,zipfile
from pathlib import Path
import json
def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('source',help='Local archive or authorized https URL of the replay snapshot')
    cli.add_argument('new_directory',type=Path)
    a=cli.parse_args()
    spec=json.loads(Path(__file__).with_name('inputs.json').read_text())
    dest=a.new_directory.resolve()
    if dest.exists():raise FileExistsError(dest)
    if '://' in a.source:
        if not a.source.startswith('https://'):raise ValueError('Only HTTPS or a local archive is supported')
        with urllib.request.urlopen(a.source,timeout=90) as response:
            if not response.geturl().startswith('https://'):raise ValueError('Insecure redirect')
            raw=response.read(128*1024*1024+1)
        if len(raw)>128*1024*1024:raise ValueError('Archive too large')
        source=io.BytesIO(raw)
    else:source=Path(a.source)
    dest.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(source) as z, tempfile.TemporaryDirectory(dir=dest.parent) as loc:
        stage=Path(loc)/'verified'
        for key,value in spec.items():
            if z.namelist().count(key)!=1:raise ValueError('Absent or duplicate member '+key)
            if z.getinfo(key).file_size!=value['bytes']:raise ValueError('Wrong length '+key)
            data=z.read(key)
            if hashlib.sha256(data).hexdigest()!=value['sha256']:raise ValueError('Wrong digest '+key)
            path=(stage/key).resolve()
            if not path.is_relative_to(stage.resolve()):raise ValueError('Bad destination')
            path.parent.mkdir(exist_ok=True,parents=True)
            with path.open('xb') as f:f.write(data)
        if dest.exists():raise FileExistsError(dest)
        stage.rename(dest)
    print('Verified',len(spec),'historical files in',dest)
if __name__=='__main__':main()
