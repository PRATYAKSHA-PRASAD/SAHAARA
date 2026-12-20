"""Fetch only the pinned model files and web runtime assets required for the PWA."""
import json,hashlib
from urllib.request import urlopen
from pathlib import Path
for name,(url,digest) in json.loads(Path('pwa/weights.json').read_text()).items():
    dest=Path('../browser-ai')/name
    dest.parent.mkdir(exist_ok=True,parents=True)
    if dest.exists():
        content=dest.read_bytes()
    else:
        with urlopen(url,timeout=180) as response:
            content=response.read()
    if hashlib.sha256(content).hexdigest()!=digest:
        raise ValueError('Unexpected file: '+name)
    if not dest.exists():
        with dest.open('xb') as file:
            file.write(content)
    print('Verified',name)
