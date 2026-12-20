self.onmessage=async({data:{mode,input,language}})=>{
 try{
  if(mode==='voice'){
   const {pipeline,env}=await import('/ai/transformers.min.js');
   env.allowRemoteModels=false;env.localModelPath='/ai/';
   env.backends.onnx.wasm.wasmPaths='/ai/';env.backends.onnx.wasm.numThreads=1;
   const transcribe=await pipeline('automatic-speech-recognition','whisper',{quantized:true});
   postMessage({working:true});
   const result=await transcribe(input,{language,task:'transcribe',max_new_tokens:90});
   postMessage({text:result.text.trim()});
  }else{
   importScripts('/ai/ort.min.js');
   ort.env.wasm.wasmPaths='/ai/';ort.env.wasm.numThreads=1;
   const [queries,text]=await (await fetch('/ai/labels.json')).json();
   const session=await ort.InferenceSession.create('/ai/vision.onnx',{executionProviders:['wasm']});
   postMessage({working:true});
   const pixels=new Uint8Array(input),votes=[];
   const n=224*224,mean=[.48145466,.4578275,.40821073],sd=[.26862954,.26130258,.27577711];
   for(let offset=0;offset<pixels.length;offset+=3*n){
    const x=new Float32Array(n*3);
    for(let i=0;i<n;i++)for(let c=0;c<3;c++)x[c*n+i]=(pixels[offset+3*i+c]/255-mean[c])/sd[c];
    const y=(await session.run({pixel_values:new ort.Tensor('float32',x,[1,3,224,224])},['image_embeds'])).image_embeds.data;
    const norm=Math.hypot(...y),scores={};
    text.forEach((v,i)=>{
     const kind=queries[i][0];
     scores[kind]=Math.max(scores[kind]??-1,v.reduce((a,b,j)=>a+b*y[j],0)/norm)
    });
    const [first,next]=Object.entries(scores).sort((a,b)=>b[1]-a[1]);
    votes.push(first[1]>=.21&&first[1]-next[1]>=.012?first[0]:'Other');
   }
   postMessage({kind:votes.find(k=>k!=='Other'&&votes.filter(x=>x===k).length>votes.length/2)||null});
  }
 }catch(e){postMessage({error:String(e).slice(0,250)})}
};
