'use client';
import {useEffect,useMemo,useRef,useState} from 'react';
import {LayoutDashboard,ArrowLeftRight,Wallet,Target,ChartNoAxesCombined,Bot,Bell,Settings,Plus,Search,Receipt,TrendingUp,TrendingDown,Send,Trash2,Sparkles,Download,Utensils,Car,ShoppingBag,FileText,GraduationCap,Film,HeartPulse,Home,Banknote,Tag,Mail,Lock,Eye,EyeOff,User,LogOut} from 'lucide-react';

const API=process.env.NEXT_PUBLIC_API_URL||'http://127.0.0.1:8000';
type Tx={id:number;description:string;merchant:string|null;amount:string;kind:string;category:string;transaction_date:string;payment_method:string};
const money=(v:any)=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(Number(v||0));
const money2=(v:any)=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',minimumFractionDigits:2,maximumFractionDigits:2}).format(Number(v||0));

function SmartSpendLogo({size=38,animated=false}:{size?:number;animated?:boolean}){
  return (
    <svg width={size} height={size} viewBox="0 0 100 100" fill="none" className="shrink-0 rounded-[22%]" aria-hidden="true">
      <defs>
        <linearGradient id="ssBgGrad" x1="0" y1="0" x2="100" y2="100" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#0B1026"/>
          <stop offset="100%" stopColor="#14143C"/>
        </linearGradient>
        <linearGradient id="ssCoinGrad" x1="28" y1="28" x2="72" y2="72" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#6EE7B7"/>
          <stop offset="50%" stopColor="#10B981"/>
          <stop offset="100%" stopColor="#047857"/>
        </linearGradient>
      </defs>
      <rect width="100" height="100" rx="22" fill="url(#ssBgGrad)"/>
      <g className={animated?'orbit-spin':''}>
        <circle cx="50" cy="52" r="34" stroke="#14B8A6" strokeWidth="1.8" strokeDasharray="36 14 18 12" opacity="0.8"/>
        <circle cx="19" cy="40" r="2.2" fill="#6EE7B7"/>
        <circle cx="77" cy="72" r="2.2" fill="#14B8A6"/>
      </g>
      <g className={animated?'coin-flip':''}>
        <circle cx="50" cy="52" r="24" fill="url(#ssCoinGrad)"/>
        <circle cx="50" cy="52" r="20" stroke="#A7F3D0" strokeWidth="1.2" opacity="0.65"/>
        <text x="50" y="61" textAnchor="middle" fill="#06281E" fontFamily="Arial,sans-serif" fontWeight="800" fontSize="26">₹</text>
      </g>
      <path className={animated?'chart-draw':''} d="M62 34L70 26L75 30L84 18" stroke="#6EE7B7" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
      <g className={animated?'sparkle-pop':''}>
        <path d="M78 18H84V24" stroke="#6EE7B7" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"/>
        <circle cx="84" cy="18" r="2.5" fill="#A7F3D0"/>
      </g>
    </svg>
  );
}

function AnimatedMoney({value}:{value:any}){
  const target=Number(value||0);
  const [disp,setDisp]=useState(0);
  useEffect(()=>{
    if(typeof window!=='undefined'&&window.matchMedia('(prefers-reduced-motion: reduce)').matches){setDisp(target);return;}
    let raf=0,start=0;const dur=1150;
    const step=(ts:number)=>{
      if(!start)start=ts;
      const p=Math.min(1,(ts-start)/dur);
      const eased=1-Math.pow(1-p,3);
      setDisp(target*eased);
      if(p<1)raf=requestAnimationFrame(step);else setDisp(target);
    };
    raf=requestAnimationFrame(step);
    return ()=>cancelAnimationFrame(raf);
  },[target]);
  return <>{money(disp)}</>;
}

const CAT_PILL:Record<string,string>={
  Food:'bg-orange-100 text-orange-700',
  Transport:'bg-sky-100 text-sky-700',
  Shopping:'bg-purple-100 text-purple-700',
  Bills:'bg-amber-100 text-amber-700',
  Education:'bg-indigo-100 text-indigo-700',
  Entertainment:'bg-pink-100 text-pink-700',
  Health:'bg-rose-100 text-rose-700',
  Rent:'bg-teal-100 text-teal-700',
  Salary:'bg-emerald-100 text-emerald-700',
  Other:'bg-slate-100 text-slate-700',
};

const CAT_ICON:Record<string,any>={
  Food:Utensils,
  Transport:Car,
  Shopping:ShoppingBag,
  Bills:FileText,
  Education:GraduationCap,
  Entertainment:Film,
  Health:HeartPulse,
  Rent:Home,
  Salary:Banknote,
  Other:Tag,
};

export default function App(){
  const [user,setUser]=useState<{id:number;name:string;email:string}|null>(null),[authChecked,setAuthChecked]=useState(false),[authMode,setAuthMode]=useState<'login'|'register'>('login'),[authErr,setAuthErr]=useState(''),[moreOpen,setMoreOpen]=useState(false);
  const [showSplash,setShowSplash]=useState(false),[splashFading,setSplashFading]=useState(false);
  const [page,setPage]=useState('Dashboard'),[summary,setSummary]=useState<any>(null),[tx,setTx]=useState<Tx[]>([]),[budgets,setBudgets]=useState<any[]>([]),[goals,setGoals]=useState<any[]>([]),[cats,setCats]=useState<any[]>([]),[notes,setNotes]=useState<any[]>([]),[analytics,setAnalytics]=useState<any[]>([]),[error,setError]=useState(''),[search,setSearch]=useState(''),[catFilter,setCatFilter]=useState('All');
  const [show,setShow]=useState(false),[desc,setDesc]=useState(''),[amt,setAmt]=useState(''),[kind,setKind]=useState('expense'),[cat,setCat]=useState('Food'),[day,setDay]=useState(new Date().toISOString().slice(0,10));
  const [chat,setChat]=useState(''),[chatHistory,setChatHistory]=useState<{role:'user'|'assistant',text:string,agent?:string,error?:boolean}[]>([]),[aiLoading,setAiLoading]=useState(false);
  const chatBoxRef=useRef<HTMLDivElement>(null);

  useEffect(()=>{if(chatBoxRef.current){chatBoxRef.current.scrollTop=chatBoxRef.current.scrollHeight}},[chatHistory,aiLoading]);

  async function call(path:string,opts?:RequestInit){
    const token=typeof window!=='undefined'?localStorage.getItem('smartspend_token'):null;
    const headers:Record<string,string>={'Content-Type':'application/json',...(opts?.headers as Record<string,string>||{})};
    if(token)headers['Authorization']=`Bearer ${token}`;
    let r=await fetch(API+path,{...opts,headers});
    if(r.status===401&&!path.startsWith('/api/auth/')){
      if(typeof window!=='undefined')localStorage.removeItem('smartspend_token');
      setUser(null);setAuthErr('Session expired. Please log in again.');
      throw new Error('Session expired');
    }
    if(!r.ok){
      let msg=await r.text();
      try{const j=JSON.parse(msg);if(j.detail)msg=j.detail;}catch{}
      throw new Error(msg);
    }
    return r.json();
  }

  async function load(){
    try{
      setError('');
      let [s,t,b,g,c,n,a]=await Promise.all(['/api/dashboard/summary','/api/transactions','/api/budgets','/api/goals','/api/categories','/api/notifications','/api/analytics/categories'].map(x=>call(x)));
      setSummary(s);setTx(t);setBudgets(b);setGoals(g);setCats(c);setNotes(n);setAnalytics(a);
    }catch(e:any){setError(e.message||'Backend unavailable')}
  }
  useEffect(()=>{
    const seen=typeof window!=='undefined'?sessionStorage.getItem('smartspend_splash_done'):'1';
    if(!seen){
      setShowSplash(true);
      const t1=setTimeout(()=>{setSplashFading(true);sessionStorage.setItem('smartspend_splash_done','1');},1900);
      const t2=setTimeout(()=>setShowSplash(false),2300);
      return ()=>{clearTimeout(t1);clearTimeout(t2);};
    }
  },[]);
  useEffect(()=>{
    const token=typeof window!=='undefined'?localStorage.getItem('smartspend_token'):null;
    if(!token){setAuthChecked(true);return;}
    call('/api/auth/me').then(u=>{setUser(u);setAuthChecked(true);load();}).catch(()=>{localStorage.removeItem('smartspend_token');setAuthChecked(true);});
  },[]);

  function logout(){
    if(typeof window!=='undefined')localStorage.removeItem('smartspend_token');
    setUser(null);setPage('Dashboard');setAuthMode('login');setAuthErr('');
  }

  async function addTx(e:any){
    e.preventDefault();
    await call('/api/transactions',{method:'POST',body:JSON.stringify({description:desc,amount:amt,kind,category:cat,transaction_date:day})});
    setShow(false);setDesc('');setAmt('');load();
  }
  async function remove(id:number){await call('/api/transactions/'+id,{method:'DELETE'});load()}

  async function ask(e:any,overrideMsg?:string){
    if(e)e.preventDefault();
    const msg=(overrideMsg??chat).trim();
    if(!msg||aiLoading)return;
    setChat('');setAiLoading(true);
    setChatHistory(h=>[...h,{role:'user',text:msg}]);
    try{
      let d=await call('/api/ai/chat',{method:'POST',body:JSON.stringify({message:msg})});
      setChatHistory(h=>[...h,{role:'assistant',agent:d.agent,text:d.answer}]);
    }catch(err:any){
      const em=err?.message||'Backend request failed';
      setChatHistory(h=>[...h,{role:'assistant',agent:'Error',text:em,error:true}]);
    }finally{setAiLoading(false)}
  }

  const monthlySeries=useMemo(()=>{
    const map:Record<string,{month:string;income:number;expense:number}>={};
    for(const t of tx){
      const m=t.transaction_date.slice(0,7);
      if(!map[m])map[m]={month:m,income:0,expense:0};
      if(t.kind==='income')map[m].income+=Number(t.amount);
      else map[m].expense+=Number(t.amount);
    }
    return Object.values(map).sort((a,b)=>a.month.localeCompare(b.month)).slice(-6);
  },[tx]);

  const maxMonthly=useMemo(()=>Math.max(1,...monthlySeries.map(m=>Math.max(m.income,m.expense))),[monthlySeries]);

  const nav=[
    ['Dashboard',LayoutDashboard],
    ['Transactions',ArrowLeftRight],
    ['Budgets',Target],
    ['Savings Goals',Wallet],
    ['Analytics',ChartNoAxesCombined],
    ['AI Assistant',Bot],
    ['Reports',Receipt],
  ] as const;

  const catChips=useMemo(()=>{
    const counts:Record<string,number>={};
    for(const t of tx){counts[t.category]=(counts[t.category]||0)+1;}
    const order=['Food','Transport','Bills','Shopping','Education','Entertainment','Health','Rent','Salary','Other'];
    const keys=Array.from(new Set([...order,...Object.keys(counts)])).filter(k=>counts[k]>0);
    return keys.map(k=>[k,counts[k]] as [string,number]);
  },[tx]);

  const shown=tx.filter(t=>(catFilter==='All'||t.category===catFilter)&&(t.description+' '+t.category).toLowerCase().includes(search.toLowerCase()));

  const chatPanel=(maxH:string)=>(
    <>
      <div ref={chatBoxRef} className={`${maxH} overflow-y-auto space-y-2.5 mb-3 pr-1`}>
        {chatHistory.length===0&&<p className="text-xs text-slate-400 py-4 text-center">Ask about food spending this month, budgets, savings advice, or forecasts.</p>}
        {chatHistory.map((m,i)=>(
          <div key={i} className={`msg-in p-3 rounded-2xl text-sm max-w-[88%] ${m.role==='user'?'bg-slate-900 text-white ml-auto':m.error?'bg-rose-50 text-rose-700 mr-auto border border-rose-200':'bg-emerald-50/90 text-slate-800 mr-auto border border-emerald-100'}`}>
            {m.agent&&<span className="font-semibold block text-[11px] text-emerald-700 mb-0.5">{m.agent}</span>}
            {m.text}
          </div>
        ))}
        {aiLoading&&<div className="msg-in p-3 rounded-2xl text-sm bg-emerald-50/80 mr-auto inline-flex items-center gap-1.5"><span className="typing-dot"/><span className="typing-dot"/><span className="typing-dot"/></div>}
      </div>
      <form onSubmit={ask} className="flex gap-2">
        <input className="field" value={chat} onChange={e=>setChat(e.target.value)} placeholder="Ask a finance question..."/>
        <button disabled={aiLoading} aria-label="Send message" className="primary px-4 disabled:opacity-50"><Send size={16}/></button>
      </form>
    </>
  );

  const splashNode=showSplash?(
    <div className={`fixed inset-0 z-50 bg-gradient-to-br from-[#0B1026] to-[#14143C] flex flex-col items-center justify-center p-6 transition-all duration-400 ${splashFading?'opacity-0 scale-105 pointer-events-none':'opacity-100 scale-100'}`}>
      <div className="mb-5 shadow-2xl"><SmartSpendLogo size={148} animated/></div>
      <h1 className="auth-item text-2xl font-bold text-white tracking-tight" style={{animationDelay:'400ms'}}>SmartSpend AI</h1>
      <p className="auth-item text-xs text-slate-300 mt-1.5" style={{animationDelay:'550ms'}}>Track. Analyse. Save smarter.</p>
      <div className="w-44 h-1 bg-white/15 rounded-full overflow-hidden mt-6"><div className="splash-bar h-full bg-gradient-to-r from-emerald-500 to-teal-400 rounded-full"/></div>
    </div>
  ):null;

  if(!authChecked)return <>{splashNode}<div className="min-h-screen flex items-center justify-center text-sm text-slate-500">Loading SmartSpend AI...</div></>;
  if(!user)return <>{splashNode}<AuthView mode={authMode} setMode={(m:any)=>{setAuthMode(m);setAuthErr('')}} err={authErr} setErr={setAuthErr} onSuccess={(u:any,t:string)=>{localStorage.setItem('smartspend_token',t);setUser(u);load();}} call={call}/></>;

  return (
    <div className="min-h-screen pb-28 md:pb-10 relative">
      {splashNode}
      {/* Soft Blurred Pastel Orbs for Glassmorphism */}
      <div className="pointer-events-none fixed inset-0 -z-10 overflow-hidden" aria-hidden="true">
        <div className="absolute -top-24 -left-20 w-80 h-80 rounded-full bg-purple-300/35 blur-3xl"/>
        <div className="absolute top-1/4 -right-20 w-96 h-96 rounded-full bg-emerald-200/40 blur-3xl"/>
        <div className="absolute bottom-10 left-1/4 w-80 h-80 rounded-full bg-sky-200/40 blur-3xl"/>
        <div className="absolute -bottom-20 right-1/4 w-72 h-72 rounded-full bg-orange-200/35 blur-3xl"/>
      </div>

      {/* Top Floating Glass Header */}
      <header className="sticky top-0 z-20 px-4 md:px-8 pt-4 pb-2">
        <div className="max-w-7xl mx-auto glass-nav rounded-full px-4 py-2.5 flex items-center justify-between gap-3">
          <div className="flex items-center gap-2 min-w-0">
            <SmartSpendLogo size={38}/>
            <span className="font-bold text-sm sm:text-base tracking-tight truncate">SmartSpend AI</span>
          </div>

          <nav className="hidden lg:flex items-center gap-1 bg-slate-100/80 p-1 rounded-full">
            {nav.map(([n])=>(
              <button key={n} onClick={()=>setPage(n)} className={`px-3.5 py-1.5 rounded-full text-xs font-medium transition ${page===n?'bg-emerald-600 text-white shadow-sm':'text-slate-600 hover:text-slate-900'}`}>{n}</button>
            ))}
          </nav>

          <div className="flex items-center gap-2 shrink-0">
            <button onClick={()=>setPage('Notifications')} aria-label="Notifications" className={`w-9 h-9 rounded-full flex items-center justify-center border transition ${page==='Notifications'?'bg-emerald-50 border-emerald-200 text-emerald-700':'bg-white/70 border-white/80 text-slate-600 hover:bg-white'}`}><Bell size={16}/></button>
            <button onClick={()=>setPage('Settings')} aria-label="Settings" className={`w-9 h-9 rounded-full flex items-center justify-center border transition ${page==='Settings'?'bg-emerald-50 border-emerald-200 text-emerald-700':'bg-white/70 border-white/80 text-slate-600 hover:bg-white'}`}><Settings size={16}/></button>
            <button onClick={()=>setShow(true)} className="primary hidden sm:inline-flex text-xs py-2 px-4"><Plus size={15}/>Add transaction</button>
            {user&&<div className="hidden sm:flex items-center gap-1.5 pl-1 border-l border-slate-200/70"><span title={user.name} className="w-8 h-8 rounded-full bg-emerald-100 text-emerald-700 font-bold text-xs flex items-center justify-center">{user.name.slice(0,1).toUpperCase()}</span><button onClick={logout} aria-label="Logout" title="Logout" className="w-8 h-8 rounded-full bg-white/70 border border-white/80 flex items-center justify-center text-slate-600 hover:text-rose-600 hover:bg-rose-50 transition"><LogOut size={14}/></button></div>}
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 md:px-8 pt-4">
        <div className="flex flex-wrap justify-between items-center gap-3 mb-6">
          <div>
            <h1 className="text-2xl md:text-3xl font-bold tracking-tight">{page}</h1>
            <p className="text-sm text-slate-500">Understand your money. Make smarter decisions.</p>
          </div>
          <div className="hidden md:flex lg:hidden gap-1.5 overflow-x-auto max-w-full pb-1">
            {nav.map(([n])=>(
              <button key={n} onClick={()=>setPage(n)} className={`px-3 py-1.5 rounded-full text-xs font-medium shrink-0 ${page===n?'bg-emerald-600 text-white':'bg-white/80 text-slate-600 border border-slate-200'}`}>{n}</button>
            ))}
          </div>
        </div>

        {error&&<div className="bg-rose-50 border border-rose-200 text-rose-700 p-4 rounded-2xl mb-5 text-sm">Backend connection issue: {error}. Start the backend using start_smartspend.bat.</div>}

        {page==='Dashboard'&&(
          <>
            <div className="grid grid-cols-2 xl:grid-cols-4 gap-3 sm:gap-4 mb-6">
              {[
                ['Balance',summary?.balance,Wallet,'bg-gradient-to-br from-emerald-50 via-white to-indigo-50','bg-emerald-100 text-emerald-700'],
                ['Income',summary?.total_income,TrendingUp,'bg-white/95','bg-emerald-100 text-emerald-700'],
                ['Expenses',summary?.total_expenses,TrendingDown,'bg-white/95','bg-rose-100 text-rose-700'],
                ['This month',summary?.monthly_expenses,Target,'bg-white/95','bg-purple-100 text-purple-700'],
              ].map(([n,v,I,cardBg,iconBg]:any,idx:number)=>(
                <div className={`card-float p-3.5 sm:p-5 min-w-0 ${cardBg}`} style={{animationDelay:`${idx*70}ms`}} key={n}>
                  <div className="flex justify-between items-center text-slate-500 text-xs sm:text-sm gap-1">
                    <span className="truncate">{n}</span>
                    <span className={`w-8 h-8 sm:w-9 sm:h-9 rounded-full flex items-center justify-center shrink-0 ${iconBg}`}><I size={16}/></span>
                  </div>
                  <div className="text-lg sm:text-2xl font-bold mt-2 sm:mt-3 tracking-tight truncate"><AnimatedMoney value={v}/></div>
                </div>
              ))}
            </div>

            <div className="grid xl:grid-cols-[1.45fr_1fr] gap-5 mb-5">
              <Panel title="Spending performance">
                {monthlySeries.length===0?(
                  <p className="text-sm text-slate-500 py-8 text-center">No monthly transaction data yet.</p>
                ):(
                  <div className="space-y-3">
                    <div className="flex items-center gap-4 text-xs text-slate-500">
                      <span className="inline-flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-emerald-500"/>Income</span>
                      <span className="inline-flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-indigo-400"/>Expenses</span>
                    </div>
                    <div key={`${page}-${monthlySeries.length}`} className="flex items-end justify-between gap-2 h-44 pt-4 overflow-hidden">
                      {monthlySeries.map((m,idx)=>(
                        <div key={m.month} className="flex flex-col items-center gap-2 h-full justify-end flex-1 min-w-0">
                          <div className="flex items-end gap-1 h-32 w-full justify-center">
                            <div title={`Income: ${money(m.income)}`} className="bar-grow w-3 sm:w-4 bg-emerald-500 rounded-t-md" style={{height:`${Math.max(4,Math.round(m.income/maxMonthly*100))}%`,animationDelay:`${idx*75}ms`}}/>
                            <div title={`Expenses: ${money(m.expense)}`} className="bar-grow w-3 sm:w-4 bg-indigo-400 rounded-t-md" style={{height:`${Math.max(4,Math.round(m.expense/maxMonthly*100))}%`,animationDelay:`${idx*75+40}ms`}}/>
                          </div>
                          <span className="text-[10px] sm:text-[11px] text-slate-500 font-medium truncate max-w-full">{m.month}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </Panel>

              <Panel title="AI financial assistant">
                {chatPanel('max-h-56')}
              </Panel>
            </div>

            <div className="grid lg:grid-cols-3 gap-5">
              <Panel title="Recent transactions"><TxRows rows={tx.slice(0,6)} remove={remove}/></Panel>
              <Panel title="Budget overview"><BudgetRows rows={budgets}/></Panel>
              <Panel title="Savings goals"><GoalRows rows={goals}/></Panel>
            </div>
          </>
        )}

        {page==='Transactions'&&(()=>{
          const filteredExp=shown.filter(t=>t.kind==='expense').reduce((s,t)=>s+Number(t.amount),0);
          const filteredInc=shown.filter(t=>t.kind==='income').reduce((s,t)=>s+Number(t.amount),0);
          return (
          <div className="space-y-4">
            <div className="card-float p-5 space-y-3.5">
              <div className="flex items-center gap-2.5 bg-white/75 border border-white/90 rounded-full px-4 py-2.5 w-full shadow-xs focus-within:ring-2 focus-within:ring-emerald-500/40">
                <Search size={17} className="text-slate-400 shrink-0"/>
                <input className="w-full bg-transparent outline-none text-sm" value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search transactions or categories..."/>
              </div>
              <div className="flex gap-2.5 overflow-x-auto md:flex-wrap no-scrollbar py-1.5 px-0.5">
                <button type="button" aria-pressed={catFilter==='All'} onClick={()=>setCatFilter('All')} className={`h-[42px] px-4 rounded-full inline-flex items-center justify-center gap-2 whitespace-nowrap text-sm font-semibold leading-none shrink-0 transition hover:-translate-y-0.5 hover:shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-500 ${catFilter==='All'?'bg-emerald-600 text-white shadow-sm scale-[1.02]':'bg-white/65 text-slate-700 border border-white/80 hover:bg-white/90'}`}>
                  <span>All</span>
                  <span className={`min-w-[24px] h-6 px-[7px] rounded-full inline-flex items-center justify-center text-xs font-bold leading-none ${catFilter==='All'?'bg-white/25 text-white':'bg-slate-200/75 text-slate-700'}`}>{tx.length}</span>
                </button>
                {catChips.map(([c,cnt])=>{
                  const Icon=CAT_ICON[c]||Tag;
                  const active=catFilter===c;
                  return (
                    <button key={c} type="button" aria-pressed={active} onClick={()=>setCatFilter(c)} className={`h-[42px] px-4 rounded-full inline-flex items-center justify-center gap-2 whitespace-nowrap text-sm font-semibold leading-none shrink-0 transition hover:-translate-y-0.5 hover:shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-500 ${active?'bg-emerald-600 text-white shadow-sm scale-[1.02]':`${CAT_PILL[c]||CAT_PILL.Other} border border-white/75`}`}>
                      <Icon size={16} className="shrink-0"/>
                      <span>{c}</span>
                      <span className={`min-w-[24px] h-6 px-[7px] rounded-full inline-flex items-center justify-center text-xs font-bold leading-none ${active?'bg-white/25 text-white':'bg-white/70 text-slate-800'}`}>{cnt}</span>
                    </button>
                  );
                })}
              </div>
              <div className="flex flex-wrap items-center gap-x-5 gap-y-1 text-xs text-slate-600 pt-1 border-t border-white/60">
                <span>Showing <b className="text-slate-900">{shown.length}</b> {shown.length===1?'transaction':'transactions'}</span>
                <span>Expenses: <b className="text-slate-900">{money(filteredExp)}</b></span>
                {(filteredInc>0||catFilter==='All')&&<span>Income: <b className="text-emerald-700">{money(filteredInc)}</b></span>}
              </div>
            </div>

            <Panel title="Transactions">
              {shown.length===0?(
                <div className="py-10 text-center">
                  <div className="w-12 h-12 rounded-full bg-slate-100 text-slate-400 flex items-center justify-center mx-auto mb-3"><Search size={20}/></div>
                  <p className="text-sm text-slate-600 font-medium mb-3">No transactions found for this category/search.</p>
                  {(catFilter!=='All'||search.trim()!=='')&&<button type="button" onClick={()=>{setCatFilter('All');setSearch('')}} className="secondary text-xs">Clear filters</button>}
                </div>
              ):(
                <div key={`${catFilter}-${search}`} className="space-y-5">
                  {Object.entries(shown.reduce((groups:Record<string,Tx[]>,t)=>{
                    const d=new Date(t.transaction_date+'T00:00:00');
                    const label=isNaN(d.getTime())?t.transaction_date.slice(0,7):d.toLocaleDateString('en-IN',{month:'long',year:'numeric'});
                    (groups[label]=groups[label]||[]).push(t);
                    return groups;
                  },{})).map(([groupLabel,items])=>(
                    <div key={groupLabel}>
                      <div className="flex justify-between items-center text-[11px] uppercase tracking-wider text-slate-400 font-semibold mb-2 px-1">
                        <span>{groupLabel}</span>
                        <span>{items.length} {items.length===1?'item':'items'} · {money(items.reduce((s,x)=>s+Number(x.amount),0))}</span>
                      </div>
                      <div className="space-y-2">
                        {items.map((t,idx)=>{
                          const Icon=CAT_ICON[t.category]||Tag;
                          return (
                            <div key={t.id} style={{animationDelay:`${Math.min(idx,10)*25}ms`}} className="msg-in group flex justify-between items-center p-3 rounded-2xl bg-white/55 hover:bg-white/85 border border-white/75 transition shadow-xs gap-3">
                              <div className="flex items-center gap-3 min-w-0">
                                <span className={`w-10 h-10 rounded-full flex items-center justify-center shrink-0 ${CAT_PILL[t.category]||CAT_PILL.Other}`}><Icon size={17}/></span>
                                <div className="min-w-0">
                                  <b className="block truncate font-semibold text-sm text-slate-800">{t.description}</b>
                                  <span className="text-xs text-slate-500">{t.category} · {t.transaction_date}</span>
                                </div>
                              </div>
                              <div className="flex items-center gap-2.5 shrink-0">
                                <b className={`text-sm md:text-base ${t.kind==='income'?'text-emerald-600':'text-slate-900'}`}>{t.kind==='income'?'+':'-'}{money(t.amount)}</b>
                                <button aria-label="Delete transaction" onClick={()=>remove(t.id)} className="w-8 h-8 rounded-full bg-white/70 border border-white/80 flex items-center justify-center text-slate-400 hover:text-rose-600 hover:bg-rose-50 md:opacity-0 md:group-hover:opacity-100 transition"><Trash2 size={14}/></button>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </Panel>
          </div>
        );})()}

        {page==='Budgets'&&(
          <div className="grid lg:grid-cols-2 gap-5">
            <Panel title="Create budget"><BudgetForm refresh={load} cats={cats}/></Panel>
            <Panel title="Budget progress"><BudgetRows rows={budgets}/></Panel>
          </div>
        )}

        {page==='Savings Goals'&&(
          <div className="grid lg:grid-cols-2 gap-5">
            <Panel title="Create savings goal"><GoalForm refresh={load}/></Panel>
            <Panel title="Goal progress"><GoalRows rows={goals}/></Panel>
          </div>
        )}

        {page==='Analytics'&&(
          <div className="grid md:grid-cols-2 gap-5">
            <Panel title="Expenses by category">
              {analytics.length===0?(
                <p className="text-sm text-slate-500">No expenses recorded yet.</p>
              ):(
                analytics.map((a:any,idx:number)=>(
                  <div key={`${page}-${a.category}`} className="mb-3.5">
                    <div className="flex justify-between text-sm mb-1">
                      <span className="font-medium">{a.category}</span>
                      <span className="text-slate-600">{money2(a.amount)} ({a.percent}%)</span>
                    </div>
                    <div className="h-2.5 bg-slate-100 rounded-full overflow-hidden">
                      <div className="bar-fill-x h-2.5 bg-emerald-500 rounded-full" style={{width:`${Math.min(100,a.percent)}%`,animationDelay:`${idx*65}ms`}}/>
                    </div>
                  </div>
                ))
              )}
            </Panel>
            <Panel title="Financial overview">
              <p className="text-3xl font-bold">{money(summary?.total_expenses)}</p>
              <p className="text-sm text-slate-500 mt-1">Total expenses across recorded dates</p>
              <p className="mt-4 text-sm font-medium text-slate-700">{summary?.transaction_count||0} {summary?.transaction_count===1?'transaction':'transactions'} recorded</p>
            </Panel>
          </div>
        )}

        {page==='AI Assistant'&&(
          <Panel title="SmartSpend Agentic Assistant">
            <div className="flex flex-wrap gap-2 mb-4">
              {['Analyse my expenses','Check my budget','Predict next month spending','Find unusual transactions','Show my savings goals','Suggest category for groceries'].map(q=>(
                <button type="button" disabled={aiLoading} className="border border-slate-200 bg-slate-50 hover:bg-emerald-50 hover:border-emerald-200 rounded-full px-3.5 py-1.5 text-xs font-medium transition disabled:opacity-50" onClick={()=>ask(null,q)} key={q}>{q}</button>
              ))}
            </div>
            {chatPanel('max-h-80')}
            <p className="text-xs text-slate-400 mt-4">Local deterministic agents. Forecasts are estimates; anomaly flags are for review, not fraud verdicts.</p>
          </Panel>
        )}

        {page==='Reports'&&(
          <Panel title="Financial reports">
            <p className="text-sm text-slate-600 mb-4">Download your recorded transactions as a CSV spreadsheet for offline review.</p>
            <button className="primary" onClick={()=>{
              let csv=['Date,Description,Category,Type,Amount'].concat(tx.map(t=>`${t.transaction_date},"${t.description}",${t.category},${t.kind},${t.amount}`)).join('\n');
              let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv'}));a.download='smartspend_report.csv';a.click();
            }}><Download size={16}/>Download CSV report</button>
          </Panel>
        )}

        {page==='Notifications'&&(
          <Panel title="Budget alerts">
            {notes.length?notes.map((n:any)=>(
              <div className="border-b border-slate-100 py-3 last:border-0" key={n.id}>
                <b className="text-sm">{n.title}</b>
                <p className="text-sm text-slate-500 mt-0.5">{n.message}</p>
              </div>
            )):<p className="text-sm text-slate-500">No alerts yet.</p>}
          </Panel>
        )}

        {page==='Settings'&&(
          <Panel title="Demo data & environment">
            <p className="text-sm text-slate-600 mb-4">Local SQLite database · Native Windows FastAPI + Next.js.</p>
            <button className="secondary" onClick={async()=>{await call('/api/demo/seed',{method:'POST'});load()}}>Seed demo transactions (if empty)</button>
          </Panel>
        )}
      </main>

      {/* Mobile Bottom Glass Navigation */}
      <nav className="md:hidden fixed bottom-0 inset-x-0 z-30 glass-nav rounded-none border-x-0 border-b-0 px-2 pt-1.5 pb-[max(0.5rem,env(safe-area-inset-bottom))] flex items-center justify-around">
        <button onClick={()=>{setPage('Dashboard');setMoreOpen(false);}} className={`flex flex-col items-center p-2 min-w-[44px] text-[10px] ${page==='Dashboard'?'text-emerald-600 font-semibold':'text-slate-500'}`}><LayoutDashboard size={18}/>Home</button>
        <button onClick={()=>{setPage('Transactions');setMoreOpen(false);}} className={`flex flex-col items-center p-2 min-w-[44px] text-[10px] ${page==='Transactions'?'text-emerald-600 font-semibold':'text-slate-500'}`}><ArrowLeftRight size={18}/>Txns</button>
        <button onClick={()=>setShow(true)} aria-label="Add transaction" className="w-12 h-12 -mt-5 rounded-full bg-emerald-600 text-white shadow-lg flex items-center justify-center"><Plus size={22}/></button>
        <button onClick={()=>{setPage('Budgets');setMoreOpen(false);}} className={`flex flex-col items-center p-2 min-w-[44px] text-[10px] ${page==='Budgets'?'text-emerald-600 font-semibold':'text-slate-500'}`}><Target size={18}/>Budgets</button>
        <button onClick={()=>setMoreOpen(!moreOpen)} className={`flex flex-col items-center p-2 min-w-[44px] text-[10px] ${['Savings Goals','Analytics','AI Assistant','Reports'].includes(page)?'text-emerald-600 font-semibold':'text-slate-500'}`}><Sparkles size={18}/>More</button>
      </nav>

      {moreOpen&&(
        <div className="md:hidden fixed inset-x-4 bottom-20 z-30 card-float p-3 grid grid-cols-2 gap-2">
          {['Savings Goals','Analytics','AI Assistant','Reports'].map(p=>(
            <button key={p} onClick={()=>{setPage(p);setMoreOpen(false);}} className={`p-2.5 rounded-xl text-xs font-semibold text-left ${page===p?'bg-emerald-600 text-white':'bg-white/70 text-slate-700'}`}>{p}</button>
          ))}
          {user&&<button onClick={()=>{setMoreOpen(false);logout();}} className="col-span-2 p-2.5 rounded-xl text-xs font-semibold text-rose-600 bg-rose-50 text-center">Logout ({user.name})</button>}
        </div>
      )}

      {show&&(
        <div className="fixed inset-0 z-40 bg-slate-900/35 backdrop-blur-xs flex items-center justify-center p-4">
          <form onSubmit={addTx} className="card-float p-6 w-full max-w-md space-y-3 bg-white">
            <h2 className="text-lg font-bold">Add transaction</h2>
            <input className="field" placeholder="Description" value={desc} onChange={e=>setDesc(e.target.value)} required/>
            <input className="field" type="number" step="0.01" placeholder="Amount" value={amt} onChange={e=>setAmt(e.target.value)} required/>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <select className="field" value={kind} onChange={e=>setKind(e.target.value)}><option value="expense">Expense</option><option value="income">Income</option></select>
              <select className="field" value={cat} onChange={e=>setCat(e.target.value)}>{cats.map((c:any)=><option key={c.id} value={c.name}>{c.name}</option>)}</select>
            </div>
            <input className="field" type="date" value={day} onChange={e=>setDay(e.target.value)} required/>
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" onClick={()=>setShow(false)} className="secondary">Cancel</button>
              <button className="primary">Save</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}

function Panel({title,delay=0,children}:any){
  return (
    <div className="card-float p-5" style={{animationDelay:`${delay}ms`}}>
      <h2 className="font-semibold text-base mb-3.5 text-slate-800">{title}</h2>
      {children}
    </div>
  );
}

function TxRows({rows,remove}:any){
  return rows.length?rows.map((t:Tx)=>(
    <div className="flex justify-between items-center border-b border-slate-100 py-2.5 last:border-0 text-sm gap-2" key={t.id}>
      <div className="flex items-center gap-3 min-w-0">
        <span className={`px-2.5 py-1 rounded-full text-[11px] font-medium shrink-0 ${CAT_PILL[t.category]||CAT_PILL.Other}`}>{t.category}</span>
        <div className="min-w-0">
          <b className="block truncate font-medium text-slate-800">{t.description}</b>
          <span className="text-xs text-slate-400">{t.transaction_date}</span>
        </div>
      </div>
      <div className="flex items-center gap-2 shrink-0">
        <b className={t.kind==='income'?'text-emerald-600':'text-slate-800'}>{t.kind==='income'?'+':'-'}{money(t.amount)}</b>
        <button aria-label="Delete transaction" onClick={()=>remove(t.id)} className="text-slate-300 hover:text-rose-500 p-1 transition"><Trash2 size={14}/></button>
      </div>
    </div>
  )):<p className="text-sm text-slate-500">No transactions yet.</p>;
}

function BudgetRows({rows}:any){
  const [ready,setReady]=useState(false);
  useEffect(()=>{const t=setTimeout(()=>setReady(true),60);return ()=>clearTimeout(t)},[]);
  return rows.length?rows.map((b:any)=>(
    <div className="mb-4 last:mb-0" key={b.id}>
      <div className="flex justify-between text-sm">
        <b>{b.name} · <span className="font-normal text-slate-500">{b.category||'Overall'}</span></b>
        <span className="font-medium">{money(b.used)} / {money(b.amount)}</span>
      </div>
      <div className="bg-slate-100 h-2.5 rounded-full mt-2 overflow-hidden">
        <div className="bg-emerald-500 h-2.5 rounded-full transition-all duration-1000 ease-out" style={{width:ready?Math.min(100,b.percent)+'%':'0%'}}/>
      </div>
      <p className="text-xs text-slate-400 mt-1">{b.percent}% · {b.month}</p>
    </div>
  )):<p className="text-sm text-slate-500">No budgets created.</p>;
}

function GoalRows({rows}:any){
  const [ready,setReady]=useState(false);
  useEffect(()=>{const t=setTimeout(()=>setReady(true),60);return ()=>clearTimeout(t)},[]);
  return rows.length?rows.map((g:any)=>(
    <div className="mb-4 last:mb-0" key={g.id}>
      <div className="flex justify-between text-sm">
        <b>{g.name}</b>
        <span className="font-medium">{money(g.saved_amount)} / {money(g.target_amount)}</span>
      </div>
      <div className="bg-slate-100 h-2.5 rounded-full mt-2 overflow-hidden">
        <div className="bg-indigo-500 h-2.5 rounded-full transition-all duration-1000 ease-out" style={{width:ready?Math.min(100,g.percent)+'%':'0%'}}/>
      </div>
      <p className="text-xs text-slate-400 mt-1">{g.percent}% saved</p>
    </div>
  )):<p className="text-sm text-slate-500">No savings goals.</p>;
}

function BudgetForm({refresh,cats}:any){
  const expCats=(cats||[]).filter((c:any)=>c.kind==='expense');
  const [name,SN]=useState('Food budget'),[amount,SA]=useState('5000'),[month,SM]=useState(new Date().toISOString().slice(0,7)),[cat,SC]=useState('Food');
  return (
    <form className="space-y-3" onSubmit={async e=>{
      e.preventDefault();
      if(!name.trim()||Number(amount)<=0||!month)return;
      await fetch(API+'/api/budgets',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name.trim(),amount,month,threshold:80,category:cat||null})});
      refresh();
    }}>
      <input className="field" value={name} onChange={e=>SN(e.target.value)} required placeholder="Budget name"/>
      <input className="field" type="number" min="1" step="0.01" value={amount} onChange={e=>SA(e.target.value)} required placeholder="Amount"/>
      <input className="field" type="month" value={month} onChange={e=>SM(e.target.value)} required/>
      <select className="field" value={cat} onChange={e=>SC(e.target.value)}>
        <option value="">Overall (All expenses)</option>
        {expCats.map((c:any)=><option key={c.id} value={c.name}>{c.name}</option>)}
      </select>
      <button className="primary">Save budget</button>
    </form>
  );
}

function GoalForm({refresh}:any){
  const [name,SN]=useState('Emergency fund'),[target,ST]=useState('50000'),[saved,SS]=useState('5000');
  return (
    <form className="space-y-3" onSubmit={async e=>{
      e.preventDefault();
      await fetch(API+'/api/goals',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name,target_amount:target,saved_amount:saved})});
      refresh();
    }}>
      <input className="field" value={name} onChange={e=>SN(e.target.value)} placeholder="Goal name"/>
      <input className="field" type="number" value={target} onChange={e=>ST(e.target.value)} placeholder="Target amount"/>
      <input className="field" type="number" value={saved} onChange={e=>SS(e.target.value)} placeholder="Saved amount"/>
      <button className="primary">Save goal</button>
    </form>
  );
}

function AuthView({mode,setMode,err,setErr,onSuccess,call}:any){
  const [name,setName]=useState(''),[email,setEmail]=useState(''),[pw,setPw]=useState(''),[cpw,setCpw]=useState(''),[showPw,setShowPw]=useState(false),[loading,setLoading]=useState(false),[filledFlash,setFilledFlash]=useState(false);
  async function submit(e:any){
    e.preventDefault();setErr('');
    if(mode==='register'){
      if(!name.trim()){setErr('Name is required.');return;}
      if(!email.includes('@')){setErr('Please enter a valid email.');return;}
      if(pw.length<8){setErr('Password must be at least 8 characters.');return;}
      if(pw!==cpw){setErr('Passwords do not match.');return;}
    }
    setLoading(true);
    try{
      const path=mode==='login'?'/api/auth/login':'/api/auth/register';
      const body=mode==='login'?{email,password:pw}:{name:name.trim(),email,password:pw};
      const res=await call(path,{method:'POST',body:JSON.stringify(body)});
      onSuccess(res.user,res.token);
    }catch(ex:any){
      setErr(ex?.message||'Authentication failed');
    }finally{setLoading(false);}
  }
  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative">
      <div className="pointer-events-none fixed inset-0 -z-10 overflow-hidden" aria-hidden="true">
        <div className="blob-float absolute -top-24 -left-20 w-80 h-80 rounded-full bg-purple-300/35 blur-3xl" style={{animationDuration:'14s'}}/>
        <div className="blob-float absolute top-1/4 -right-20 w-96 h-96 rounded-full bg-emerald-200/40 blur-3xl" style={{animationDuration:'18s'}}/>
        <div className="blob-float absolute bottom-10 left-1/4 w-80 h-80 rounded-full bg-sky-200/40 blur-3xl" style={{animationDuration:'16s'}}/>
        <div className="blob-float absolute -bottom-20 right-1/4 w-72 h-72 rounded-full bg-orange-200/35 blur-3xl" style={{animationDuration:'20s'}}/>
      </div>
      <div key={mode} className="card-float auth-card-in p-7 w-full max-w-md">
        <div className="auth-item flex flex-col items-center text-center mb-5" style={{animationDelay:'60ms'}}>
          <div className="logo-float mb-3 shadow-lg"><SmartSpendLogo size={80}/></div>
          <span className="font-bold text-lg tracking-tight">SmartSpend AI</span>
        </div>
        <h1 className="auth-item text-2xl font-bold tracking-tight" style={{animationDelay:'120ms'}}>{mode==='login'?'Welcome back':'Create account'}</h1>
        <p className="auth-item text-sm text-slate-500 mt-1 mb-5" style={{animationDelay:'180ms'}}>{mode==='login'?'Sign in to view your finances and AI insights.':'Start tracking your expenses with SmartSpend AI.'}</p>
        {err&&<div key={err} className="shake-once bg-rose-50 border border-rose-200 text-rose-700 p-3 rounded-2xl mb-4 text-xs font-medium">{err}</div>}
        <form onSubmit={submit} className="space-y-3">
          {mode==='register'&&(
            <div className="auth-item relative" style={{animationDelay:'240ms'}}><User size={16} className="absolute left-3.5 top-3.5 text-slate-400"/><input className="field pl-10" placeholder="Full name" value={name} onChange={e=>setName(e.target.value)} required/></div>
          )}
          <div className="auth-item relative" style={{animationDelay:'240ms'}}><Mail size={16} className="absolute left-3.5 top-3.5 text-slate-400"/><input className={`field pl-10 ${filledFlash?'autofill-glow':''}`} type="email" placeholder="Email address" value={email} onChange={e=>setEmail(e.target.value)} required/></div>
          <div className="auth-item relative" style={{animationDelay:'300ms'}}><Lock size={16} className="absolute left-3.5 top-3.5 text-slate-400"/><input className={`field pl-10 pr-10 ${filledFlash?'autofill-glow':''}`} type={showPw?'text':'password'} placeholder="Password" value={pw} onChange={e=>setPw(e.target.value)} required/><button type="button" aria-label="Toggle password" onClick={()=>setShowPw(!showPw)} className="absolute right-3.5 top-3 text-slate-400 hover:text-slate-600 transition">{showPw?<EyeOff size={16}/>:<Eye size={16}/>}</button></div>
          {mode==='register'&&(
            <div className="auth-item relative" style={{animationDelay:'360ms'}}><Lock size={16} className="absolute left-3.5 top-3.5 text-slate-400"/><input className="field pl-10" type={showPw?'text':'password'} placeholder="Confirm password" value={cpw} onChange={e=>setCpw(e.target.value)} required/></div>
          )}
          <button disabled={loading} className="auth-item primary w-full py-2.5 disabled:opacity-50" style={{animationDelay:'360ms'}}>{loading?<span className="inline-flex items-center gap-1.5"><span className="typing-dot bg-white"/><span className="typing-dot bg-white"/><span className="typing-dot bg-white"/></span>:mode==='login'?'Login':'Create account'}</button>
        </form>
        {mode==='login'&&(
          <button type="button" onClick={()=>{setEmail('demo@smartspend.local');setPw('demo1234');setErr('');setFilledFlash(true);setTimeout(()=>setFilledFlash(false),800);}} className="auth-item mt-4 w-full text-left p-3.5 rounded-2xl bg-emerald-50/75 hover:bg-emerald-100/80 hover:-translate-y-0.5 active:scale-[0.99] border border-emerald-200/80 text-xs text-slate-600 cursor-pointer transition focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-emerald-500" style={{animationDelay:'420ms'}}>
            <div className="flex items-center justify-between gap-2 mb-1">
              <b className="text-emerald-800">Demo Account (Local Demo)</b>
              <span className="text-[11px] font-semibold text-emerald-700 bg-emerald-600/10 px-2 py-0.5 rounded-full whitespace-nowrap shrink-0">Tap to fill</span>
            </div>
            Email: <code className="font-semibold">demo@smartspend.local</code> · Password: <code className="font-semibold">demo1234</code>
          </button>
        )}
        <p className="auth-item text-center text-xs text-slate-500 mt-5" style={{animationDelay:'480ms'}}>
          {mode==='login'?'New to SmartSpend AI? ':'Already have an account? '}
          <button type="button" onClick={()=>setMode(mode==='login'?'register':'login')} className="text-emerald-700 font-semibold hover:underline">{mode==='login'?'Create account':'Sign in'}</button>
        </p>
      </div>
    </div>
  );
}
