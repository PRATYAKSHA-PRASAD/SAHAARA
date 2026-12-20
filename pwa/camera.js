 let camera,videoRec,camTimer,interval,generation=0;
 const liveBox=document.createElement('div');
 box.insertBefore(liveBox,$('file').parentNode);
 function closeCamera(){
  generation++;clearTimeout(camTimer);clearInterval(interval);
  if(videoRec){videoRec.onstop=null;if(videoRec.state==='recording')videoRec.stop();videoRec=null}
  camera?.getTracks().forEach(x=>x.stop());camera=null;liveBox.replaceChildren();
 }
 window.addEventListener('pagehide',closeCamera);
 if(!voice)for(const [button,input] of [['snap','still'],['film','clip']]){
   const picker=$(input),movie=button==='film';
   picker.onchange=()=>{const f=picker.files[0];picker.value='';if(f){$('file').value='';load(f)}};
   $(button).onclick=async()=>{
    clear.click();closeCamera();const token=generation;
    liveBox.textContent=t('Allow camera access in the browser…','कैमरे की अनुमति दें…');
    try{
     if(!navigator.mediaDevices?.getUserMedia||movie&&!window.MediaRecorder)throw Error();
     const stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:960}},audio:false});
     if(!box.isConnected||generation!==token){stream.getTracks().forEach(x=>x.stop());return}
     camera=stream;
     liveBox.innerHTML='<video muted playsinline autoplay style="width:100%;max-height:40vh"></video><button disabled id="captureNow"></button> <button id="cancelCam" class="outline"></button>';
     const v=liveBox.querySelector('video'),btn=$('captureNow');
     $('cancelCam').textContent=t('Cancel','रद्द करें');$('cancelCam').onclick=closeCamera;
     v.muted=true;v.srcObject=stream;await v.play();
     btn.disabled=false;btn.textContent=movie?t('Start silent video','वीडियो शुरू करें'):t('Capture','फ़ोटो लें');
     btn.onclick=()=>{
      if(!movie){
       const c=document.createElement('canvas');c.width=v.videoWidth;c.height=v.videoHeight;
       c.getContext('2d').drawImage(v,0,0);closeCamera();
       c.toBlob(f=>{if(f&&box.isConnected)load(f)},'image/jpeg',.88);return
      }
      if(videoRec?.state==='recording'){videoRec.stop();return}
      try{
       const parts=[],samples=[];
       const canvas=document.createElement('canvas');canvas.width=canvas.height=224;
       const sample=()=>{
        const ctx=canvas.getContext('2d',{willReadFrequently:true});
        ctx.drawImage(v,0,0,224,224);
        samples.push(ctx.getImageData(0,0,224,224).data)
       };
       sample();interval=setInterval(sample,750);videoRec=new MediaRecorder(stream);
       const start=performance.now();
       videoRec.ondataavailable=e=>parts.push(e.data);
       videoRec.onstop=()=>{
        const f=new Blob(parts,{type:videoRec.mimeType.split(';')[0]});
        f.frames=new Uint8Array(3*224*224*3);
        let pos=0;
        for(const fraction of [.15,.5,.85]){
         const frame=samples[Math.floor(fraction*samples.length)];
         for(let i=0;i<frame.length;i++)if(i%4!==3)f.frames[pos++]=frame[i]
        }
        f.recordedSeconds=(performance.now()-start)/1000;
        closeCamera();if(box.isConnected)load(f)
       };
       videoRec.start();btn.textContent=t('Stop video','वीडियो रोकें');
       camTimer=setTimeout(()=>{if(videoRec?.state==='recording')videoRec.stop()},19000);
      }catch{closeCamera();picker.click()}
     };
    }catch(e){
     if(!box.isConnected||generation!==token)return;
     closeCamera();liveBox.textContent=t('Camera unavailable. Check browser and phone camera permissions, or use the file picker.','कैमरे की अनुमति जाँचें या फ़ाइल चुनें।');
     const alt=document.createElement('button');alt.textContent=t('Open device picker','फ़ाइल चुनें');alt.onclick=()=>picker.click();liveBox.append(alt)
    }
   };
 }
