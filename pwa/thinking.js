 const controls=document.createElement('div');
 controls.innerHTML=`${voice?`<label>${t('Spoken language','भाषा')}<select id="speechLang"><option value="en">English</option><option value="hi">हिन्दी / Hinglish</option></select></label>`:''}
 <button id="think" disabled>${voice?t('Transcribe on device','आवाज़ से लिखें'):t('Suggest hazard on device','खतरे का सुझाव लें')}</button>
 <p class="note">${t('Optional model download on first use','पहली बार वैकल्पिक मॉडल डाउनलोड')} · ${voice?'55':'100'} MB · Wi-Fi ${t('recommended. Check every suggestion.','बेहतर है। सुझाव जाँचें।')}</p><div role="status" id="aiStatus"></div>`;
 box.append(controls);
 if(voice)$('speechLang').value=hi?'hi':'en';
 const think=$('think'),status=$('aiStatus');
 let worker,deadline;
 function resetAI(){
  worker?.terminate();worker=null;clearTimeout(deadline);think.disabled=true;status.textContent='';
 }
 think.onclick=async()=>{
  const version=revision;
  think.disabled=true;
  status.textContent=t('Loading model on this device…','मॉडल लोड हो रहा है…');
  function finish(msg){
   if(!box.isConnected||version!==revision)return;
   resetAI();think.disabled=false;status.textContent=msg
  }
  const failed=()=>finish(t('Could not run on this device. Check your connection or choose details manually.','मॉडल नहीं चला। कनेक्शन जाँचें या विवरण स्वयं चुनें।'));
  try{
   let input;
   if(voice){
    const ctx=new AudioContext({sampleRate:16000});
    try{input=(await ctx.decodeAudioData(await blob.arrayBuffer())).getChannelData(0).slice(0,320000)}finally{await ctx.close()}
    if(!input.some(x=>Math.abs(x)>.01))return finish(t('No clear speech. Try again.','आवाज़ स्पष्ट नहीं है।'))
   }else input=blob.frames||await frames(preview);
   if(!box.isConnected||version!==revision)return;
   worker=new Worker('/infer.js');
   deadline=setTimeout(failed,150000);
   worker.onerror=failed;
   worker.onmessage=({data:r})=>{
    if(!box.isConnected||version!==revision)return;
    if(r.working){status.textContent=t('Analysing locally…','जाँच जारी है…');return}
    if(r.error){console.warn(r.error);failed();return}
    if(voice){
     if(!r.text)return finish(t('Speech unclear. Try again.','आवाज़ स्पष्ट नहीं।'));
     if($('note').value.trim()&&!confirm(t('Replace your draft with the transcript?','लिखा संदेश बदलें?')))return finish('');
     $('note').value=r.text;
     $('read').click();
     finish(t('Review the transcript and suggested details before confirming.','शब्द और सुझाव जाँचें।'));
    }else{
     if(!r.kind)return finish(t('No confident match. Choose the issue below.','खतरा स्वयं चुनें।'));
     $('kind').value=r.kind;$('kind').dispatchEvent(new Event('change'));
     finish(t('Suggested hazard — ','सुझाव — ')+label(r.kind)+t('. Verify it below.','। जाँचें।'));
    }
   };
   worker.postMessage({mode,input,language:$('speechLang')?.value})
  }catch{failed()}
 };
