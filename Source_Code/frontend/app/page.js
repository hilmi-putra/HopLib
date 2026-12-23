'use client';

import {LoanGrid,Catalog} from './catalog';
import {useEffect, useLayoutEffect, useState, useRef} from 'react';

function Icon({name, size=22}) {
  const paths = {
    book:'M12 6Q6 3 2 5V19Q6 17 12 20Q18 17 22 19V5Q18 3 12 6V20',
    user:'M16 8a4 4 0 1 1-8 0a4 4 0 1 1 8 0M4 21a8 7 0 0 1 16 0',
    arrow:'M3 12H21M14 5L21 12L14 19',
    bell:'M3 17Q6 14 6 10a6 6 0 0 1 12 0Q18 14 21 17ZM10 21h4',
    down:'M6 9l6 6 6-6',
    plus:'M12 4V20M4 12H20',
    inbox:'M3 14L7 5H17L21 14V20H3ZM3 14H9L10 16H14L15 14H21'
  };
  return <svg aria-hidden="true" width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.65" strokeLinecap="round" strokeLinejoin="round"><path d={paths[name]}/></svg>;
}

function BookPicker({books,book,onChange}){
  const [open,setOpen]=useState(false);
  const [active,setActive]=useState(0);
  const picker=useRef(null);
  const ids=Object.keys(books);
  useLayoutEffect(()=>{
    if(!open)return;
    const trigger=picker.current.querySelector('.trigger');
    const menu=picker.current.querySelector('[role=listbox]');
    function place(){
      const rect=trigger.getBoundingClientRect();
      const above=rect.top-16, below=window.innerHeight-rect.bottom-16;
      const up=above>=menu.scrollHeight+2 || above>below;
      menu.classList.toggle('above',up);
      menu.style.maxHeight=Math.max(0,up?above:below)+'px';
    }
    place();
    window.addEventListener('resize',place);
    window.addEventListener('scroll',place);
    return ()=>{
      window.removeEventListener('resize',place);
      window.removeEventListener('scroll',place);
    };
  },[open]);
  useLayoutEffect(()=>{
    if(!open)return;
    const item=picker.current.querySelector('.highlight');
    if(!item)return;
    const list=item.parentElement;
    if(item.offsetTop<list.scrollTop)list.scrollTop=item.offsetTop;
    else if(item.offsetTop+item.offsetHeight>list.scrollTop+list.clientHeight)
      list.scrollTop=item.offsetTop+item.offsetHeight-list.clientHeight;
  },[open,active]);
  useEffect(()=>{
    if(!open)return;
    function outside(e){
      if(!picker.current?.contains(e.target))setOpen(false);
    }
    document.addEventListener('pointerdown',outside);
    return ()=>document.removeEventListener('pointerdown',outside);
  },[open]);
  function toggle(){
    setActive(Math.max(0,ids.indexOf(book)));
    setOpen(!open);
  }
  function choose(id){
    onChange(id);
    setOpen(false);
  }
  function keys(e){
    if(e.key==='Escape'){setOpen(false);return}
    if(!ids.length)return;
    if(e.key==='ArrowDown'||e.key==='ArrowUp'){
      e.preventDefault();
      if(!open)toggle();
      else setActive((active+(e.key==='ArrowDown'?1:-1)+ids.length)%ids.length);
    }else if(open&&['Enter',' '].includes(e.key)){
      e.preventDefault();
      choose(ids[active]);
    }
  }
  return <div className="picker" ref={picker}>
    <label id="title-label" htmlFor="title-trigger">Judul buku</label>
    <input type="hidden" name="book" value={book}/>
    <div className="menuAnchor">
    <button type="button" className="trigger" id="title-trigger" role="combobox"
      aria-labelledby="title-label" aria-expanded={open} aria-controls="titles"
      aria-activedescendant={open?ids[active]:undefined} aria-required="true"
      disabled={!ids.length} onClick={toggle} onKeyDown={keys} onBlur={()=>setOpen(false)}>
      <Icon name="book"/><span>{books[book]?.[0]||'Pilih judul buku'}</span>
      {books[book]&&<Stock n={books[book][1]}/>}<Icon name="down" size={18}/>
    </button>
    <div id="titles" role="listbox" aria-labelledby="title-label" hidden={!open}>
      {ids.map((id,i)=><div key={id} role="option" id={id} aria-selected={book===id}
        className={i===active?'highlight':''} onMouseDown={e=>e.preventDefault()}
        onMouseEnter={()=>setActive(i)} onClick={()=>choose(id)}>
        <span className="cover" aria-hidden="true">{id.slice(1)}</span>
        <span>{books[id][0]}</span><Stock n={books[id][1]}/>
      </div>)}
    </div>
    </div>
  </div>
}

function Stock({n}){
  return <span className={n?'stock':'stock sold'}>{n?n+' tersedia':'Habis'}</span>
}

export default function Home(){
  const [state,setState]=useState({books:{},loans:[]});
  const [live,setLive]=useState(null);
  const [message,setMessage]=useState('');
  const [busy,setBusy]=useState(false);
  const [filter,setFilter]=useState('Semua');
  const [book,setBook]=useState('');
  const history=useRef(null);
  useEffect(()=>{
    let closed=false,timer;
    async function refresh(){
      try{
        const res=await fetch('/api',{cache:'no-store',signal:AbortSignal.timeout(5000)});
        if(!res.ok) throw Error();
        const data=await res.json();
        if(!closed){setState(data);setLive(true)}
      }catch{if(!closed)setLive(false)}
      if(!closed)timer=setTimeout(refresh,1500);
    }
    refresh();
    return ()=>{closed=true;clearTimeout(timer)};
  },[]);
  async function submit(e){
    e.preventDefault();
    setBusy(true);
    setMessage('');
    try{
      const res=await fetch('/api',{method:'POST',body:new FormData(e.currentTarget)});
      const data=await res.json();
      if(res.ok){
        setFilter('Semua');
        history.current.scrollTop=0;
        setMessage('Pengajuan #'+data.id.slice(0,6)+' terkirim.');
      }else setMessage(data.error);
    }catch{setMessage('Gagal terhubung. Periksa riwayat sebelum mencoba lagi.')}
    finally{setBusy(false)}
  }
  const rows=state.loans.filter(r=>filter==='Semua'||r.status===filter);
  return <>
    <header>
      <nav><strong><img src="/hoplib.svg" alt="" width="40" height="40"/>HopLib</strong><span>Perpustakaan Digital</span>
        <a href="#katalog">Koleksi</a><a href="#aktivitas"><Icon name="bell" size={18}/>Aktivitas</a>
      </nav>
      <div className="hero">
        <LoanGrid state={state} live={live}/><div className="intro">
          <h1>Pinjam buku<br/>digital.</h1>
          <a href="#katalog">Lihat koleksi <Icon name="arrow"/></a>
        </div>
        
      </div>
    </header>
    <Catalog state={state} pick={id=>{setBook(id);setMessage("");document.querySelector("input[name=npm]").focus()}}/>
    <main>
      <form onSubmit={submit}>
        <h2><Icon name="plus"/>Pengajuan baru</h2>
        <label>NPM anggota<div className="field"><Icon name="user"/><input placeholder="Masukkan 9 digit NPM" name="npm" required inputMode="numeric" pattern="[0-9]{9}" maxLength={9}/></div></label>
        <BookPicker books={state.books} book={book} onChange={setBook}/>
        <button type="submit" disabled={busy||!live||!book}>{busy?'Mengirim…':'Ajukan pinjaman'}<Icon name="arrow"/></button>
        <p role="status">{message||'Maksimal 2 buku per anggota.'}</p>
      </form>
      <section id="aktivitas">
        <div className="heading"><h2><Icon name="bell"/>Aktivitas & notifikasi</h2>
          <span className={live?'online':'offline'}>{live===null?'Memuat':live?'Terhubung':'Terputus'}</span>
        </div>
        <div className="filters">{['Semua','Menunggu','Disetujui','Ditolak'].map(f=><button key={f} aria-pressed={filter===f} onClick={()=>{setFilter(f);history.current.scrollTop=0}}>{f}</button>)}</div>
        <div ref={history} className="feed">
          {!rows.length&&<div className="empty"><Icon name="inbox" size={46}/><b>{live===false?'API tidak terhubung':live===null?'Memuat aktivitas…':filter==='Semua'?'Belum ada pengajuan':'Tidak ada hasil'}</b><p>{live===false?'Periksa server HopLib.':filter==='Semua'?'Riwayat pinjamanmu akan muncul di sini.':'Coba pilih status lain.'}</p></div>}
          {rows.map(r=><article key={r.id}>
            <b>{state.books[r.book][0]}</b><span className={r.status}>{r.status}</span>
            <p>{r.npm} · {new Date(r.created.replace(' ','T')+'Z').toLocaleString('id-ID',{timeZone:'Asia/Jakarta',dateStyle:'medium',timeStyle:'short'})} WIB · #{r.id.slice(0,6)}</p>
            {r.notified?r.reason:r.status==='Menunggu'?'Menunggu validasi':r.reason?'Menunggu notifikasi':'Periksa koneksi broker'}
          </article>)}
        </div>
      </section>
    </main>
    <footer>HopLib &nbsp; / &nbsp; Demo lokal · Aktivitas semua anggota</footer>
  </>
}

