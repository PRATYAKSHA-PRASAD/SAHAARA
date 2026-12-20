"""Run from repo root. Downloads the exact Pyodide build to a sibling directory."""
from pathlib import Path
from urllib.request import urlopen
from hashlib import sha256
target=Path('../pwa-runtime')
target.mkdir(exist_ok=True)
expected={'LICENSE.txt': '1f256ecad192880510e84ad60474eab7589218784b9a50bc7ceee34c2b91f1d5', 'pyodide-lock.json': '9c45b916001a750f4102fc287494f3eab215909c7535c626a20db80fd6333e2c', 'pyodide.asm.js': '6b4c90de5b7172873f04f21884d0e9d2274e305fe32116558fe3e4fbe3618d51', 'pyodide.asm.wasm': 'a50dd1843f805a0b7c45b61037ee0d7b26dfe85efe0e18ef95a34ad24e401f5f', 'pyodide.js': 'b4cb23a53aba19c221659b9fb40a2f18281d685691dc06647fb0afd0681baf98', 'python_stdlib.zip': '16611534726e5d8ac2bd8f926410b2dcb8d6f49aa24913463533b457a2115c16', 'sqlite3-1.0.0-cp312-cp312-pyodide_2024_0_wasm32.whl': '43061928762b03482676a1e11dcef99a003148e59fe914b6a3e41180c382cfc3'}
for name,digest in expected.items():
    path=target/name
    url='https://cdn.jsdelivr.net/pyodide/v0.27.7/full/'+name
    if name=='LICENSE.txt':
        url='https://raw.githubusercontent.com/pyodide/pyodide/0.27.7/LICENSE'
    data=path.read_bytes() if path.exists() else urlopen(url,timeout=120).read()
    if sha256(data).hexdigest()!=digest:
        raise ValueError('Unexpected content for '+name)
    if not path.exists():
        with path.open('xb') as file:
            file.write(data)
    print('Verified',name)
