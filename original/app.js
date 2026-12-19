;(() => {
  const $ = (query, from = document) => from.querySelector(query);
  const $$ = (query, from = document) => [...from.querySelectorAll(query)];
  // Restore external references and native jumps after the previewer rewrites fragment links.
  const base = $('base[href]');
  if (base) {
    base.remove();
    for (const a of $$("a[data-source]")) a.href = a.dataset.source;
    for (const a of $$("a:not([target])")) {
      if (a.hash && document.getElementById(a.hash.slice(1))) a.setAttribute("href", a.hash);
    }
  }
  const past = {ppl:'brief', history:'brief', materials:'brief', inventory:'path', sft:'audit', example:'protocol', fields1:'stages', fields2:'evaluation', observations:'evaluation', training:'decision', learning:'decision', budget:'decision', scores:'stages'};
  const go = () => {
    let key = location.hash.slice(1);
    if (key && Object.hasOwn(past, key)) {
      key = past[key];
      history.replaceState(null, '', '#'+key);
    }
    const el = document.getElementById(key);
    if (el) el.scrollIntoView({block:"start"});
  };
  if (location.hash) {
    requestAnimationFrame(async () => {
      document.documentElement.getBoundingClientRect();
      await document.fonts.ready;
      requestAnimationFrame(go);
    });
  }
  window.addEventListener('hashchange', () => {
    if (Object.hasOwn(past, location.hash.slice(1))) {
       const name=past[location.hash.slice(1)];
       history.replaceState(null, '', '#'+name);
       document.getElementById(name).scrollIntoView();
    }
  });
  const nav=$('nav'), menu=$('.contents'), book=$$('.leaf'), entries=$$('#sections a');
  const switchMenu = flag => {
    menu.setAttribute('aria-expanded', String(flag));
    nav.classList.toggle('expanded', flag);
    $('span', menu).textContent=flag?'−':'+';
  };
  menu.addEventListener('click',()=>switchMenu(!nav.classList.contains('expanded')));
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape' && nav.classList.contains('expanded')) {
      switchMenu(false);
      menu.focus();
    }
  });
  document.addEventListener('click',e=>{ if(!menu.contains(e.target) && nav.classList.contains('expanded')) switchMenu(false); });
  let scheduled=false, active=-1;
  const update = () => {
    scheduled=false;
    const y = innerHeight*.34;
    const idx = Math.max(0, book.findLastIndex(s=>s.getBoundingClientRect().top<y));
    if (active!==idx){
      if(active>=0) entries[active].removeAttribute('aria-current');
      entries[idx].setAttribute('aria-current','location'); active=idx;
    }
    $('progress').value=100*scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight);
  };
  const queue=()=>{ if(!scheduled) requestAnimationFrame(update); scheduled=true };
  addEventListener('scroll',queue,{passive:true}); addEventListener('resize',queue); update();
  for (const group of $$('[data-choose]')) {
    const panel=document.getElementById(group.dataset.choose);
    const views=$$('.variant',panel);
    panel.setAttribute('aria-live','polite');
    for (const button of $$('button',group)) {
      button.addEventListener('click',()=>{
        const index=button.dataset.index;
        for(const b of $$('button',group)) b.setAttribute('aria-pressed',String(button===b));
        for(const view of views) view.hidden=view.dataset.index!==index;
        queue();
      });
    }
  }
  $('.getpdf').addEventListener('click',()=>{
    const payload=$('#paperdata').content.textContent.trim();
    if(!payload) return;
    const bytes=Uint8Array.from(atob(payload),c=>c.charCodeAt(0));
    const url=URL.createObjectURL(new Blob([bytes],{type:'application/pdf'}));
    const a=document.createElement('a');
    a.href=url;
    a.download='Big-Mochi-2.pdf';
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),60000);
  });
})();
