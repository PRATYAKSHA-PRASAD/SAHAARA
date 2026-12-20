function media(){
 const voice=mode==='voice',box=$('media'),enabled=false;
 box.innerHTML=`<h3>${voice?t('Your voice note','अपनी आवाज़'):t('Public scene only','केवल सार्वजनिक दृश्य')}</h3>
 <p>${voice?t('Record yourself, then tap Transcribe. Check the words and edit your draft.','केवल अपनी आवाज़ रिकॉर्ड करें। सुनकर नीचे ज़रूरी बातें लिखें। या आवाज़ से लिखें चुनें।'):t('Use a fictional street scene without people, faces, number plates or addresses. Check the preview before asking for a suggestion.','काल्पनिक सड़क का दृश्य चुनें। व्यक्ति, चेहरा, वाहन नंबर या पता न दिखाएँ। देखकर खतरा खुद चुनें।')}</p>
 <p class="note">${t('On device · 20 MB maximum, clips up to 20 seconds. Only the details you enter go into the report. Media stays on this device.','केवल पूर्वावलोकन · 20 MB तक, अधिकतम 20 सेकंड। रिपोर्ट में केवल भरी हुई जानकारी जाएगी। फ़ाइल इसी डिवाइस पर रहेगी।')}</p>
 <div class="actions">${voice?`<button id="record" class="outline">${icon('mic')}${t('Record voice','रिकॉर्ड करें')}</button>`:`<button class="outline" id="snap">${icon('camera')}${t('Take photo','फ़ोटो लें')}</button><button class="outline" id="film">${t('Record video','वीडियो बनाएँ')}</button>
 <input hidden id="still" type="file" accept="image/*" capture="environment"><input hidden id="clip" type="file" accept="video/*" capture="environment">`}</div>
 <label>${voice?t('Choose audio','ऑडियो चुनें'):t('Choose a photo or video','फ़ोटो या वीडियो चुनें')}<input id="file" type="file" accept="${voice?'audio/*,.webm,.m4a,.ogg,.aac':'image/jpeg,image/png,image/webp,video/mp4,video/webm,video/quicktime'}"></label>
 <div id="preview" role="status"></div><button id="clearMedia" class="outline" hidden>${t('Clear preview','पूर्वावलोकन हटाएँ')}</button>`;
 const clear=$('clearMedia');
 clear.onclick=()=>{++revision;cleanup();$('file').value='';$('preview').replaceChildren();clear.hidden=true};
