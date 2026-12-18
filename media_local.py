"""Isolated offline inference worker. Stdin is mono PCM or 224px RGB, never a path."""
import sys, os, json
from pathlib import Path

os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',OMP_NUM_THREADS='2')
HOME=Path(sys.argv[1]) if __name__=='__main__' else Path('.')
LABELS={
    'Street waste':['a pile of discarded garbage bags and litter on a street','a roadside dump of trash and plastic rubbish'],
    'Road damage':['a pothole in a damaged asphalt road','a cracked broken paved road with holes'],
    'Dense fog':['a road disappearing into thick white fog','dense winter fog obscuring a city street'],
    'Blocked road':['a fallen tree blocking a road','a barricade across a closed road'],
    'Other':['a clear clean road in good condition','an ordinary household object indoors','a portrait of a person','a group of people','a traffic accident with cars','a graphic drawing or plain empty background','a scenic landscape in good weather']
}

def image(raw):
    import numpy as np
    import onnxruntime as ort
    from tokenizers import Tokenizer
    folder=HOME/'vision'
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=2
    def embed(kind,inputs):
        model=ort.InferenceSession(str(folder/(kind+'_model_quantized.onnx')),sess_options=opts,providers=['CPUExecutionProvider'])
        result=model.run([('image' if kind=='vision' else 'text')+'_embeds'],{i.name:inputs[i.name] for i in model.get_inputs()})[0]
        return result/np.maximum(1e-8,np.linalg.norm(result,axis=-1,keepdims=True))
    tok=Tokenizer.from_file(str(folder/'tokenizer.json'))
    tok.enable_padding(pad_id=49407,pad_token='<|endoftext|>')
    queries=[(k,'a photo of '+label) for k,words in LABELS.items() for label in words]
    tokens=tok.encode_batch([q for _,q in queries])
    text=embed('text',dict(input_ids=np.array([t.ids for t in tokens],dtype=np.int64),
                          attention_mask=np.array([t.attention_mask for t in tokens],dtype=np.int64)))
    pixels=np.frombuffer(raw,dtype=np.uint8).reshape(-1,224,224,3)/255.
    pixels=(pixels-[.48145466,.4578275,.40821073])/[.26862954,.26130258,.27577711]
    visual=embed('vision',{'pixel_values':pixels.transpose(0,3,1,2).astype('float32')})
    votes=[]
    for sim in visual@text.T:
        scores=sorted(((max(float(v) for v,(c,_) in zip(sim,queries) if c==k),k) for k in LABELS),reverse=True)
        best,kind=scores[0]
        votes.append(kind if best>=.21 and best-scores[1][0]>=.012 else 'Other')
    winner=max(sorted(set(votes)),key=votes.count)
    return dict(kind=winner if winner!='Other' and votes.count(winner)>len(votes)/2 else None,frames=len(votes))

def voice(raw,lang):
    from faster_whisper import WhisperModel
    import numpy as np
    samples=np.frombuffer(raw,dtype='<i2').astype('float32')/32768
    if np.max(np.abs(samples))<.01:return dict(text='')
    # Level quiet speech without amplifying silence. Preserve pauses and endings.
    samples=np.pad(samples*min(6.,.9/float(np.max(np.abs(samples)))),(3200,6400))
    model=WhisperModel(str(HOME/'voice'),device='cpu',compute_type='int8',cpu_threads=3,local_files_only=True)
    segments,_=model.transcribe(samples,language=None if lang=='auto' else lang,
        beam_size=5,condition_on_previous_text=False,without_timestamps=True,
        hotwords='Patna Junction, Gandhi Maidan, Danapur, Kankarbagh, Boring Road, Rajendra Nagar')
    return dict(text=' '.join(s.text.strip() for s in segments)[:600])

if __name__=='__main__':
    data=sys.stdin.buffer.read()
    print(json.dumps(image(data) if sys.argv[2]=='vision' else voice(data,sys.argv[2])))
