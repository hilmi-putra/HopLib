import {memo,useEffect,useRef,useState} from 'react';

const cells=[10,20,29,13,26,18];
const date=t=>new Date(t.replace(' ','T')+'Z').toLocaleString('id-ID',{
  timeZone:'Asia/Jakarta',dateStyle:'medium',timeStyle:'short'
});

export function LoanGrid({state,live}){
  const [focus,setFocus]=useState(null);
  const slots=Object.entries(state.capacity||{}).flatMap(([id,count])=>{
    const loans=state.active.filter(r=>r.book===id);
    return Array.from({length:count},(_,i)=>({id,title:state.books[id][0],loan:loans[i]}));
  });
  const selected=slots[focus];
  const r=selected?.loan;
  return <div className="board" onMouseLeave={()=>setFocus(null)}
    onKeyDown={e=>{if(e.key==='Escape')setFocus(null)}}>
    {Array.from({length:40},(_,n)=>{
      const i=cells.indexOf(n), slot=slots[i];
      if(!slot)return <i key={n} onMouseEnter={()=>setFocus(null)}/>;
      return <button key={n} className={slot.loan?'taken':'free'}
        aria-label={slot.title+(slot.loan?' dipinjam':' tersedia')}
        onMouseEnter={()=>setFocus(i)} onFocus={()=>setFocus(i)}
        onClick={()=>setFocus(i)} onBlur={()=>setFocus(null)}>
        {slot.loan?<svg viewBox="0 0 24 24" width="26" stroke="currentColor" fill="none" strokeWidth="1.6"><circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/></svg>:slot.id}
      </button>
    })}
    <div className="boardNote" role="status">
      {selected?<><strong>{selected.title}</strong> {r?'NPM ••••••'+r.suffix+' · '+date(r.created)+' WIB':'Tersedia untuk dipinjam'}</>:
        live===false?'Data tidak terhubung':state.active?<><strong>{state.active.length} / {slots.length} dipinjam</strong> Arahkan atau ketuk kotak buku</>:'Memuat pinjaman…'}
    </div>
  </div>
}

// Dot radius varies across each cover to create a two-colour print pattern.
const Print=memo(function Print({index}){
  const ref=useRef(null);
  useEffect(()=>{
    const ctx=ref.current.getContext('2d');
    const {sin,cos,hypot}=Math;
    ctx.fillStyle='#155bf5';
    for(let j=0;j<58;j++)for(let i=0;i<100;i++){
      const x=(i-50)/15,y=(j-29)/15;
      const tone=[
        ()=>sin(2*x+sin(3*y))+cos(2*y-x)+.4*sin(3*x+y),
        ()=>cos(5*hypot(x+.9,y-.5)+1.5*sin(2*x+y))+.6*sin(x-y),
        ()=>sin(2*y+2*sin(x*1.7))+cos(3*x-y)+.4*sin(x+y),
        ()=>cos(4*y+3*cos(x+1))+.75*sin(3*x+y)
      ][index%4]();
      ctx.beginPath();
      ctx.arc(i*8+4,j*8+4,Math.max(.15,Math.min(5.9,3.3+tone*2.65)),0,2*Math.PI);
      ctx.fill();
    }
  },[index]);
  return <canvas aria-hidden="true" width="800" height="464" ref={ref}/>;
});

export function Catalog({state,pick}){
  const [tab,setTab]=useState(0);
  return <div className="catalog" id="katalog">
    <div className="tabs">{['Semua buku','Tersedia','Dipinjam','Stok habis'].map((label,i)=>
      <button key={label} aria-pressed={tab===i} onClick={()=>setTab(i)}>{label}</button>)}</div>
    <div className="shelf">
      {Object.entries(state.books).map(([id,[title,n]],index)=>{
        const used=state.active?.filter(r=>r.book===id).length||0;
        if(![true,n>0,used>0,!n][tab])return null;
        return <button className="tile" key={id} onClick={()=>pick(id)}>
          <div className="poster"><Print index={index}/><span>{id}</span>
            <span>{n?n+' tersedia':'Stok habis'}</span></div>
          <div className="caption"><b>{title}</b>
            <div>{used} dipinjam <span>↗</span></div>
          </div>
        </button>
      })}
    </div>
  </div>
}
