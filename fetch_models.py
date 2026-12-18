"""Explicit opt-in, one-time download. No report data is used."""
from pathlib import Path
from urllib.request import urlopen,Request
from concurrent.futures import ThreadPoolExecutor
import os, hashlib, shutil, json

HOME=Path(os.environ.get('SAHAARA_MODELS',Path(__file__).resolve().parent.parent/'Sahaara-ML'))
MODELS=[
    ('vision','Xenova/clip-vit-base-patch32','6b7c523703ae26e39be4b03774966f8571c7f523',
     ['onnx/vision_model_quantized.onnx','onnx/text_model_quantized.onnx','tokenizer.json']),
    ('voice','Systran/faster-whisper-base','ebe41f70d5b6dfa9166e2c581c45c9c0cfc57b66',
     ['config.json','model.bin','tokenizer.json','vocabulary.txt'])
]

def fetch(spec):
    folder,repo,revision,files=spec
    with urlopen(f'https://huggingface.co/api/models/{repo}/revision/{revision}?blobs=true',timeout=60) as r:
        info={f['rfilename']:f for f in json.load(r)['siblings']}
    for file in files:
        dest=HOME/folder/Path(file).name
        dest.parent.mkdir(parents=True,exist_ok=True)
        meta=info[file]
        def verify(path):
            if path.stat().st_size!=meta['size']:return False
            if 'lfs' in meta:
                with path.open('rb') as src:
                    return hashlib.file_digest(src,'sha256').hexdigest()==meta['lfs']['sha256']
            data=path.read_bytes()
            return hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==meta['blobId']
        if dest.exists() and verify(dest):continue
        temp=dest.with_suffix(dest.suffix+'.part')
        print('Fetching',file,flush=True)
        url=f'https://huggingface.co/{repo}/resolve/{revision}/{file}?download=true'
        for attempt in range(5):
            offset=temp.stat().st_size if temp.exists() else 0
            if offset==meta['size'] and verify(temp):break
            if offset>=meta['size']:offset=0
            headers={'Range':f'bytes={offset}-'} if offset else {}
            try:
                with urlopen(Request(url,headers=headers),timeout=90) as r:
                    resume=offset and r.status==206
                    if resume and not r.headers.get('Content-Range','').startswith(f'bytes {offset}-'):
                        raise ValueError('Unexpected byte range')
                    with temp.open('ab' if resume else 'wb') as out:
                        shutil.copyfileobj(r,out)
                if verify(temp):break
            except OSError:
                if attempt==4:raise
        if not verify(temp):raise ValueError('Checksum failed '+file)
        temp.replace(dest)
        print('Verified',file,flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(2) as workers:
        list(workers.map(fetch,MODELS))
