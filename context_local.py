"""Fixed city weather request and bounded offline media adapters."""
import json,math,os,subprocess,threading,time
from pathlib import Path
from urllib.request import urlopen

ROOT=Path(__file__).resolve().parent
HOME=Path(os.environ.get('SAHAARA_MODELS',ROOT.parent/'Sahaara-ML'))
PY=HOME/'env'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')
URL=('https://api.open-meteo.com/v1/forecast?latitude=25.61&longitude=85.14'
     '&current=temperature_2m,weather_code,is_day&timezone=Asia%2FKolkata')
_cache={}
_weather_lock=threading.Lock()
_worker=threading.Lock()

def weather(lat=25.61,lon=85.14):
    # Only city centres are used. No report text, device coordinates or map pins.
    with _weather_lock:
        point=(round(lat,2),round(lon,2))
        if point in _cache and _cache[point][0]>time.monotonic():return _cache[point][1]
        url=URL.replace('25.61',str(point[0])).replace('85.14',str(point[1]))
        try:
            with urlopen(url,timeout=6) as response:
                cur=json.load(response)['current']
            temp=float(cur['temperature_2m'])
            if not math.isfinite(temp):raise ValueError()
            result=dict(temperature=round(temp,1),code=int(cur['weather_code']),is_day=cur.get('is_day')==1,at=cur['time'])
        except (OSError,ValueError,KeyError,TypeError):
            return {'unavailable':True}
        if len(_cache)>=64:_cache.pop(next(iter(_cache)))
        _cache[point]=(time.monotonic()+900,result)
        return result

def capabilities():
    return {kind:PY.is_file() and all((HOME/kind/f).is_file() for f in files)
            for kind,files in [('vision',['vision_model_quantized.onnx','text_model_quantized.onnx','tokenizer.json']),
                               ('voice',['config.json','model.bin','tokenizer.json','vocabulary.txt'])]}

def infer(kind,raw,language):
    if not capabilities().get(kind) or language not in ('auto','hi','en'):
        raise ValueError('Local model unavailable. Use the manual fields.')
    if not _worker.acquire(blocking=False):raise ValueError('Local model busy. Retry shortly.')
    try:
        cmd=[str(PY),'-I',str(ROOT/'media_local.py'),str(HOME),'vision' if kind=='vision' else language]
        result=subprocess.run(cmd,input=raw,capture_output=True,timeout=90,check=True)
        return json.loads(result.stdout)
    except (OSError,subprocess.SubprocessError,ValueError) as exc:
        raise ValueError('Local analysis failed. Please review manually.') from exc
    finally:
        _worker.release()

