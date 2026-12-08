window.rwRead=async()=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));for(let i=0;i<20&&document.querySelectorAll('#textbox').length<2;i++)await sl(500);await sl(1500);const tb=[...document.querySelectorAll('#textbox')].map(e=>e.innerText);const more=[...document.querySelectorAll('ytcp-button,button')].find(b=>/^show more$/i.test(b.innerText.trim()));if(more){more.click();await sl(800)}return [tb[0],tb[1].split('Tazama maudhui')[0].split('Simulizi nyingine')[0].split('Subscribe')[0].trim(),[...document.querySelectorAll('ytcp-chip-bar ytcp-chip')].map(c=>c.innerText.trim()).join(', ')]};
window.rwApply=async(id,T,D,TAGS,save)=>{const sl=ms=>new Promise(r=>setTimeout(r,ms));const log=[];
for(let i=0;i<20&&document.querySelectorAll('#textbox').length<2;i++)await sl(500);
const tb=[...document.querySelectorAll('#textbox')];
for(const [el,v] of [[tb[0],T],[tb[1],D]]){el.focus();document.execCommand('selectAll',false,null);document.execCommand('insertText',false,v);el.dispatchEvent(new Event('input',{bubbles:true}));}
log.push('title='+tb[0].innerText.slice(0,50));
const more=[...document.querySelectorAll('ytcp-button,button')].find(b=>/^show more$/i.test(b.innerText.trim()));if(more){more.click();await sl(800)}
const bar=document.querySelector('ytcp-chip-bar');const clr=bar?.querySelector('#clear-button');if(clr){clr.click();await sl(300)}
const inp=bar.querySelector('#text-input');inp.focus();
for(const t of TAGS){inp.value=t;inp.dispatchEvent(new Event('input',{bubbles:true}));inp.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true}));await sl(60)}
log.push('tags='+bar.querySelectorAll('ytcp-chip').length);
const r=await fetch('https://raw.githubusercontent.com/RadiibrahimNuhu1207/radis-world-media/main/yt/'+id+'.jpg?'+Date.now());
if(r.ok){const b=await r.blob();const f=new File([b],id+'.jpg',{type:'image/jpeg'});const dt=new DataTransfer();dt.items.add(f);const fl=document.querySelector('#file-loader');fl.files=dt.files;fl.dispatchEvent(new Event('change',{bubbles:true}));await sl(4000);log.push('thumb '+b.size)}else log.push('NO THUMB '+r.status);
if(save){const sv=document.querySelector('#save');sv.click();await sl(5000);log.push('saved='+sv.hasAttribute('disabled')+' '+(document.querySelector('tp-yt-paper-toast, ytcp-toast')?.innerText||''))}
return log};
'rw loaded';
