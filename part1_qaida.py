<!DOCTYPE html>
<html lang="ur" dir="rtl">
<head>
  <meta charset="UTF-8">
  <title>Custom Quran & Qaida</title>
  <style>
    @font-face { font-family: 'IndopakNastaleeq'; src: url('./fonts/indopak-nastaleeq.woff2') format('woff2'); }
    body { font-family: system-ui, sans-serif; background: #f4f6f8; margin: 0; padding: 20px; }
    .container { max-width: 900px; margin: auto; background: #fff; padding: 20px; border-radius: 12px; }
    .tabs, .controls { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 15px; }
    button, select { padding: 8px 14px; font-size: 15px; border-radius: 8px; border: 1px solid #ccc; cursor: pointer; background: #fff; }
    .active { background: #0b4f32; color: #fff; border-color: #0b4f32; }
    .ayah { padding: 15px 0; border-bottom: 1px solid #eee; }
    .ar { font-family: 'IndopakNastaleeq', serif; font-size: 30px; line-height: 2.2; color: #0b4f32; }
    .tr { font-size: 18px; margin: 8px 0; }
    .taf { display: none; background: #fffaf0; padding: 12px; border-right: 4px solid #dd6b20; margin-top: 10px; }
    .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(115px, 1fr)); gap: 12px; }
    .box { border: 2px solid #e2e8f0; border-radius: 10px; padding: 12px; text-align: center; cursor: pointer; }
    .box:hover { border-color: #0b4f32; }
    .box.bold .ar { color: #0b4f32; }
    .box.soft .ar { color: #2b6cb0; }
    .b-btn { display: none; width: 100%; margin-top: 6px; font-size: 12px; padding: 4px; }
    .t-mode .b-btn { display: block; }
  </style>
</head>
<body>
  <div class="container">
    <div class="tabs">
      <button id="bQ" class="active" onclick="tab('q')">📖 قرآنِ پاک</button>
      <button id="bK" onclick="tab('k')">📚 قرآنی قاعدہ</button>
    </div>
    <div id="secQ">
      <div class="controls">
        <select id="sSel"></select>
        <select id="scSel"><option value="./Arabic/quran-indopak-nastaleeq.json">انڈو پاک</option><option value="./Arabic/quran-uthmani.json">عثمانی</option></select>
        <select id="trSel"><option value="./Translations/ur-kanzuliman.json">کنزالایمان</option><option value="./Translations/ur-qadri.json">عرفان القرآن</option><option value="./Translations/en-ahmedraza.json">English</option></select>
      </div>
      <div id="qBox">لوڈ ہو رہا ہے...</div>
    </div>
    <div id="secK" style="display:none;">
      <div class="controls">
        <select id="lSel"></select>
        <button id="tBtn" onclick="tMode()">🎙️ ٹیچر آڈیو موڈ: بند</button>
      </div>
      <p id="inst" style="background:#e6fffa;padding:10px;border-radius:8px;"></p>
      <div id="kGrid" class="grid"></div>
      <input type="file" id="fIn" accept="audio/*" style="display:none;">
    </div>
  </div>
  <script>
    let ar=[], tr=[], au=[], tf=[], qd=null, tm=false, upId=null, ca=JSON.parse(localStorage.getItem('q_ca')||'{}'), pl=new Audio();
    const tab = t => { secQ.style.display=t=='q'?'block':'none'; secK.style.display=t=='k'?'block':'none'; bQ.className=t=='q'?'active':''; bK.className=t=='k'?'active':''; if(t=='k'&&!qd) initK(); };
    async function initQ() {
      const [m, a] = await Promise.all([fetch('./meta/quran-meta.json').then(r=>r.json()), fetch('./Audio/ar-alafasy.json').then(r=>r.json())]); au=a;
      m.surahs.references.forEach((s,i)=>sSel.add(new Option(s.number+'. '+s.name, i)));
      sSel.onchange=scSel.onchange=trSel.onchange=loadQ; loadQ();
    }
    async function loadQ() { [ar,tr]=await Promise.all([fetch(scSel.value).then(r=>r.json()), fetch(trSel.value).then(r=>r.json())]); renderQ(); }
    async function renderQ() {
      const i=+sSel.value, n=i+1; qBox.innerHTML='لوڈ ہو رہا ہے...';
      try{ tf=await fetch('./Tafsirs/ibn-kathir/'+n+'.json').then(r=>r.json()); }catch(e){ tf=[]; }
      qBox.innerHTML='';
      ar[i].ayahs.forEach((a,x)=>{
        const t=tf.find(v=>v.verse_key==n+':'+(x+1)), d=document.createElement('div'); d.className='ayah';
        d.innerHTML=`<div class="ar">${a.text}</div><div class="tr">${tr[i].ayahs[x]?.text||''}</div><audio controls preload="none" src="${au[i].ayahs[x]?.audio||''}"></audio>`+(t?` <button onclick="this.nextElementSibling.style.display=this.nextElementSibling.style.display=='block'?'none':'block'">📖 تفسیر</button><div class="taf">${t.text}</div>`:'');
        qBox.appendChild(d);
      });
    }
    async function initK() { qd=await fetch('./quraniqaida/qaida.json').then(r=>r.json()); qd.lessons.forEach((l,i)=>lSel.add(new Option(l.name,i))); lSel.onchange=()=>renderK(+lSel.value); renderK(0); }
    const tMode = () => { tm=!tm; tBtn.textContent=tm?'🎙️ ٹیچر آڈیو موڈ: آن':'🎙️ ٹیچر آڈیو موڈ: بند'; kGrid.classList.toggle('t-mode',tm); };
    function renderK(i) {
      const l=qd.lessons[i]; inst.textContent='💡 '+l.urdu_instruction; kGrid.innerHTML='';
      l.items.forEach(it=>{
        const c=document.createElement('div'); c.className='box '+(it.type||'');
        c.innerHTML=`<div class="ar">${it.arabic}</div><div>${it.urdu}</div><button class="b-btn" onclick="event.stopPropagation();upId='${it.id}';fIn.click()">📂 آڈیو</button>`;
        c.onclick=()=>{ const s=ca[it.id]||it.custom_audio||it.default_audio; if(s){pl.src=s;pl.play();}else{const u=new SpeechSynthesisUtterance(it.arabic);u.lang='ar-SA';speechSynthesis.speak(u);} };
        kGrid.appendChild(c);
      });
    }
    fIn.onchange=e=>{ const f=e.target.files[0]; if(!f)return; const r=new FileReader(); r.onload=ev=>{ca[upId]=ev.target.result;localStorage.setItem('q_ca',JSON.stringify(ca));renderK(+lSel.value);}; r.readAsDataURL(f); };
    initQ();
  </script>
</body>
</html>
