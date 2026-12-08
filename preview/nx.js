(function(){var p=new URLSearchParams(location.search);document.body.classList.add("nx");if(p.get("tv")==="1"||window.__nxtv)document.body.classList.add("tv");var d=document.createElement("div");d.innerHTML="<nav class=\"side\" id=\"side\" aria-label=\"Menu\">\n  <a class=\"side-logo\" href=\"#home\" tabindex=\"-1\"><svg><use href=\"#logo\"/></svg></a>\n  <a href=\"#search\" data-k=\"search\"><svg class=\"i\"><use href=\"#i-search\"/></svg><span data-i=\"search\"></span></a>\n  <a href=\"#home\"><svg class=\"i\"><use href=\"#i-home\"/></svg><span data-i=\"home\"></span></a>\n  <a href=\"#stories\"><svg class=\"i\"><use href=\"#i-film\"/></svg><span data-i=\"stories\"></span></a>\n  <a href=\"#history\"><svg class=\"i\"><use href=\"#i-time\"/></svg><span data-i=\"history\"></span></a>\n  <a href=\"#books\"><svg class=\"i\"><use href=\"#i-book\"/></svg><span data-i=\"books\"></span></a>\n  <a href=\"#audiobooks\"><svg class=\"i\"><use href=\"#i-head\"/></svg><span data-i=\"audiobooks\"></span></a>\n  <a href=\"#comics\"><svg class=\"i\"><use href=\"#i-library\"/></svg><span data-i=\"comics\"></span></a>\n  <a href=\"#mylist\"><svg class=\"i\"><use href=\"#i-heart\"/></svg><span data-i=\"mylist\"></span></a>\n  <a href=\"#settings\"><svg class=\"i\"><use href=\"#i-gear\"/></svg><span data-i=\"settings\"></span></a>\n</nav>\n";var t=document.getElementById("tabs");t.parentNode.insertBefore(d.firstElementChild,t);document.querySelectorAll("#side [data-i]").forEach(function(el){try{el.textContent=t_(el.dataset.i)}catch(e){el.textContent=el.dataset.i}});})();
function t_(k){return (typeof t==="function")?t(k):k}
/* ---------- TV remote: arrow keys move between items ---------- */
(function(){
  if(!document.body.classList.contains("tv")) return;
  const sel='#side a:not([tabindex="-1"]), main a[href], main button, .sheet a[href], .sheet button, .top .tools button, .top .tools a';
  const vis=el=>{const r=el.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(el).visibility!=="hidden"&&!el.closest('.view:not(.on)')&&!(el.closest('.slide')&&!el.closest('.slide.on'))};
  const sheetOpen=()=>getComputedStyle(document.getElementById("sheet")).display!=="none";
  function cands(){let list=[...document.querySelectorAll(sel)].filter(vis);if(sheetOpen())list=list.filter(e=>e.closest('.sheet'));return list}
  function centre(r){return {x:r.left+r.width/2,y:r.top+r.height/2}}
  function move(dir){
    const cur=document.activeElement&&document.activeElement!==document.body?document.activeElement:null;
    const list=cands(); if(!cur||!list.includes(cur)){(list.find(e=>e.closest('main'))||list[0])?.focus();return}
    const a=cur.getBoundingClientRect(),c=centre(a);let best=null,bs=1e12;
    for(const el of list){if(el===cur)continue;const r=el.getBoundingClientRect(),p=centre(r);
      const dx=p.x-c.x,dy=p.y-c.y;
      if(dir==="right"&&r.left<a.right-4)continue; if(dir==="left"&&r.right>a.left+4)continue;
      if(dir==="down"&&r.top<a.bottom-4)continue; if(dir==="up"&&r.bottom>a.top+4)continue;
      const main=(dir==="left"||dir==="right")?Math.abs(dx):Math.abs(dy),side=(dir==="left"||dir==="right")?Math.abs(dy):Math.abs(dx);
      const score=main+side*((dir==="up"||dir==="down")?0.6:3);
      if(score<bs){bs=score;best=el}}
    if(best){best.focus({preventScroll:true});best.scrollIntoView({block:"center",inline:"nearest",behavior:"smooth"})}
  }
  addEventListener("keydown",e=>{
    const k=e.key,code=e.keyCode;
    if(document.querySelector('#book-ov.on,#onb.on'))return;
    if(e.target&&/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)&&!/ArrowUp|ArrowDown|Escape/.test(k))return;
    const map={ArrowRight:"right",ArrowLeft:"left",ArrowUp:"up",ArrowDown:"down"};
    if(map[k]){e.preventDefault();move(map[k]);return}
    if(k==="Escape"||k==="Backspace"||k==="GoBack"||code===10009||code===461){e.preventDefault();history.back();}
  });
  document.querySelector('#side a[href="#search"]').addEventListener("click",e=>{e.preventDefault();const q=document.getElementById("q");q.focus()});
  addEventListener("hashchange",()=>setTimeout(()=>{const h=location.hash.split("/")[0]||"#home";
    document.querySelectorAll("#side a").forEach(a=>a.classList.toggle("on",a.getAttribute("href")===h));
    const f=[...document.querySelectorAll('main .view.on a[href], main .view.on button')].find(vis); f&&f.focus({preventScroll:true})},120));
  setTimeout(()=>{const f=[...document.querySelectorAll('main a[href], main button')].find(vis);f&&f.focus()},900);
})();
