import PluginLibrary from './PluginLibrary'
import {Puzzle,BrainCircuit} from 'lucide-react'
import React,{useEffect,useRef,useState} from 'react'
import{createRoot}from'react-dom/client'
import{LibraryBig,Star,Clock3,Workflow,Copy,Search,RefreshCw,Moon,Sun,Settings2,Palette,Code2,FileText,Image,Boxes,ShieldCheck,Layers,LayoutGrid,List,ArrowRight,X,Menu,Sparkles,SlidersHorizontal,BookOpen,PanelTop,Feather,Triangle,Waypoints,Zap,Table2,Presentation,Monitor,Plus,Trash2,Archive,ChevronRight,Check,Folder,ScrollText,ArrowUpRight,FilePenLine,Command,HardDrive,Braces}from'lucide-react'
const nav={'技能库':LibraryBig,'插件管理':Puzzle,'我的收藏':Star,'最近使用':Clock3,'提示词库':ScrollText,'组合工作流':Workflow,'智能推荐':Sparkles}
const cats={'前端设计':Palette,'编程开发':Code2,'办公文档':FileText,'视觉创作':Image,'效率工具':Boxes,'安全审查':ShieldCheck,'AI 模型':BrainCircuit,'其他':Layers}
const icons={'ui-ux-pro-max':[Palette,'#7351ed'],'design-taste-frontend':[Feather,'#fb7046'],impeccable:[Sparkles,'#148e83'],codegraph:[Waypoints,'#2776ee'],'using-superpowers':[Zap,'#ef9514'],'vercel-react-best-practices':[Triangle,'#171923'],spreadsheets:[Table2,'#12935f'],presentations:[Presentation,'#eb593a'],imagegen:[Image,'#bc57e9']}
const colors=['#7652df','#2776ee','#109a76','#e65f88','#de8c13','#52617b','#8451cc','#62779d']
function Logo({i}){
 const [I,color]=icons[i.key]||[cats[i.cat]||Boxes,colors[Object.keys(cats).indexOf(i.cat)]]
 return <span className="icon" style={{backgroundColor:color}}><I size={26} fill={I===Triangle||I===Zap?'white':'none'}/></span>
}
const api=async(path,body?)=>{let res=await fetch('/'+path,body?{method:'POST',headers:{'Content-Type':'application/json','X-Hub':'1'},body:JSON.stringify(body)}:{});if(!res.ok)throw Error();return res.json()}
const norm=s=>s.toLowerCase().replace(/[\s_\-]/g,'')
const scenarios=i=>i.labels||[]
const admin='本地设置'
let queue=Promise.resolve()
function App(){
 const [d,D]=useState(null),[p,P]=useState({}),[page,G]=useState('技能库'),[q,Q]=useState(()=>new URLSearchParams(location.search).get('q')||''),[item,I]=useState(null),[tab,T]=useState(0),[draft,B]=useState(''),[toast,M]=useState(''),[group,H]=useState('全部来源'),[busy,L]=useState(false),[menu,U]=useState(false),[need,N]=useState(''),[err,E]=useState(false),[edit,A]=useState(null),[closed,C]=useState(false)
 const [syncError,SE]=useState(false),[checked,CT]=useState(0)
 const input=useRef(null),timer=useRef(null),dialog=useRef(null),current=useRef({})
 function msg(s){M(s);clearTimeout(timer.current);timer.current=setTimeout(()=>M(''),2450)}
 function save(obj,reset=false){
 let v=reset?obj:{...current.current,...obj};current.current=v;P(v)
 queue=queue.then(()=>api('save',v)).catch(()=>msg('未能保存，请检查本地服务'))}
 async function refresh(manual=true){
 L(true);try{let v=await api('refresh',{});D(v);SE(false);CT(Date.now());if(manual)msg(v.errors?'部分技能读取失败，请查看设置':'已刷新本机目录')}catch{SE(true);msg('扫描失败，已保留原目录')}finally{L(false)}}
 useEffect(()=>{api('data').then(({data,prefs})=>{D(data);P(prefs);current.current=prefs}).catch(()=>E(true))
 function key(e){if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();if(!document.querySelector('dialog[open]'))input.current?.focus()}if(e.key==='Escape')U(false)}
 window.addEventListener('keydown',key);return()=>window.removeEventListener('keydown',key)},[])
 useEffect(()=>{if(item){dialog.current?.showModal();dialog.current.scrollTop=0;}else dialog.current?.close()},[item])
 useEffect(()=>{
 if(!d||busy||closed)return
 let running=false,dead=false,last=0
 async function check(){
 if(running||dead||document.hidden||Date.now()-last<1200)return
 last=Date.now();running=true
 try{
 const r=await api('sync',{revision:d.revision})
 if(dead)return
 CT(Date.now());SE(false)
 if(r.data){
 const prev=new Set([...d.items,...d.plugins].map(i=>i.id))
 const news=[...r.data.plugins,...r.data.items].filter(i=>!prev.has(i.id))
 D(r.data)
 msg(news.length?'已发现 '+news[0].title+(news.length>1?' 等 '+news.length+' 项':''):'本机目录已更新')
 }else if(r.date!==d.date)D(prev=>({...prev,date:r.date}))
 }catch{if(!dead)SE(true)}finally{running=false}
 }
 check()
 const handle=setInterval(check,15000)
 document.addEventListener('visibilitychange',check);window.addEventListener('focus',check)
 return()=>{dead=true;clearInterval(handle);document.removeEventListener('visibilitychange',check);window.removeEventListener('focus',check)}
 },[!!d,d?.revision,busy,closed])
 if(closed)return <center>服务已停止，可以关闭此窗口。</center>
 if(!d)return <center>{err?'连接失败，请重新启动 Skill Hub':'正在读取本机技能…'}</center>
 const all=d.items,fav=p.fav||[],recent=p.recent||[],custom=p.custom||[],groups=['全部来源',...new Set(all.map(i=>i.group))],get=id=>all.find(i=>i.id===id),isFlow=page==='组合工作流',ai=page==='智能推荐',lib=page==='提示词库',settings=page===admin
 const match=s=>q.trim().toLowerCase().split(/\s+/).every(w=>norm(s).includes(norm(w)))
 let shown=all.filter(i=>(!cats[page]||i.cat===page)&&(page!=='我的收藏'||fav.includes(i.id))&&(page!=='最近使用'||recent.includes(i.id))&&(group===groups[0]||group===i.group)&&match([i.title,i.desc,i.ref,i.group,i.cat,i.url,i.raw,i.quality,...scenarios(i),...(lib?i.prompts:[])].join(' ')))
 if(page==='最近使用')shown.sort((a,b)=>recent.indexOf(a.id)-recent.indexOf(b.id))
 const score=words=>words.split(' ').reduce((a,w)=>a+(norm(need).includes(norm(w))?w.length:0),0)
 const flowList=d.flows.filter(f=>ai?(!need||score(f.words)):match(f.title+f.words+f.body)).sort((a,b)=>score(b.words)-score(a.words))
 const suggestions=all.filter(i=>i.enabled&&norm(need).length>1&&(norm(need).includes(norm(i.title))||norm(i.title+i.desc+i.key).includes(norm(need))||norm(need).includes(norm(i.key))||[...norm(need)].some((c,k)=>k>0&&/[一-龥]/.test(c)&&norm(i.title+i.desc).includes(norm(need).slice(k-1,k+1))))).slice(0,6)
 function go(n){G(n);Q('');H(groups[0]);U(false);I(null);window.scrollTo(0,0)}
 function star(i){save({fav:fav.includes(i.id)?fav.filter(x=>x!==i.id):[i.id,...fav]})}
 async function copy(s,ids=[]){try{await navigator.clipboard.writeText(s);let a=current.current;save({recent:[...new Set([...ids,...a.recent||[]])].slice(0,50),count:(a.count||0)+1});msg('已复制，粘贴到 Codex 即可使用')}catch{msg('无法访问剪贴板，请手动选择文本复制')}}
 function open(i,t=0){I(i);T(t);B(i.prompts[t]||"");A(null)}
 function customEdit(a=null){A(a||{id:Date.now(),name:'',text:''});I({editor:true});B(a?.text||'')}
 function add(){const a={id:edit?.id||Date.now(),name:edit?.name||item.title+' · '+scenarios(item)[tab],text:draft};save({custom:[a,...custom.filter(x=>x.id!==a.id)]});I(null);msg('已保存到提示词库')}
 function side(n,Icon,count=null){return <button key={n} className={'side '+(page===n?'on':'')} onClick={()=>go(n)}><Icon size={18}/>{n}<small>{count}</small></button>}
 function card(i){return <article key={i.id} className="card" onClick={()=>open(i)}>
 <div className="row"><Logo i={i}/><div className="grow"><button className="title">{i.title}</button><span className="meta">{i.group==='MCP'?'MCP 服务':i.group==='独立技能'?i.cat:i.group}{!i.enabled?' · 未启用':''} · {i.prompts.length?i.prompts.length+' 个场景':'待核对'}</span></div>
 <button title={fav.includes(i.id)?'取消收藏':'收藏'} className={'btn '+(fav.includes(i.id)?'gold':'')} onClick={e=>{e.stopPropagation();star(i)}}><Star size={18} fill={fav.includes(i.id)?'currentColor':'none'}/></button></div>
 <p>{i.desc}</p><div className="actions"><button onClick={()=>open(i)}>查看用法 <ChevronRight size={14}/></button><button title={scenarios(i)[0]||"待核对"} disabled={!i.enabled||!i.prompts.length} onClick={e=>{e.stopPropagation();copy(i.prompts[0],[i.id])}}><Copy size={14}/>{i.prompts.length?"复制提示词":"待核对"}</button></div></article>}
 function flow(f){let seq=f.ids.map(get),text='我的需求是「'+(need||'填写具体需求')+'」。请依次使用 '+seq.map(i=>i.ref).join('、')+'。'+f.body+' 请用中文汇报，标明未验证内容。'
 return <article key={f.title} className="box"><h3>{f.title}</h3><div className="tags">{seq.map(i=><button key={i.id} onClick={()=>open(i)}>{i.title}</button>)}</div><p>{f.body}</p>{!!f.missing.length&&<p>缺少或未启用 {f.missing.join('、')}</p>}<div className="row"><button className="link" onClick={()=>customEdit({name:f.title,id:Date.now(),text})}>编辑提示词</button><button className="primary" disabled={!!f.missing.length} onClick={()=>copy(text,f.ids)}><Copy/>复制组合</button></div></article>}
 const plugs=page==='插件管理',mcp=all.filter(i=>i.group==='MCP').length
 return <div className={'frame '+(p.dark?'dark ':'')+(menu?'expanded':'')}>
 {menu&&<div className="scrim" onClick={()=>U(false)}/>}
 <aside><div className="brand"><img src="logo.svg"/>Skill Hub</div>
 <nav>{Object.entries(nav).map(([n,ic])=>side(n,ic,n==='插件管理'?d.plugins.length:n==='我的收藏'?fav.filter(get).length:null))}
 <div className="label">技能分类</div>
 {Object.entries(cats).map(([n,ic])=>{let count=all.filter(i=>i.cat===n).length;return count?side(n,ic,count):null})}</nav>
 <footer>{side(admin,Settings2)}<div className="status" title={checked?"最近检查 "+new Date(checked).toLocaleTimeString():"正在检查目录"}><i style={syncError?{background:"#e79117"}:{}}/>{syncError?"同步失败，重试中":busy||!checked?"正在检查":"自动同步中"}<span>v1.3</span></div></footer></aside>
 <main><header><button className="btn mobile" aria-label="菜单" onClick={()=>U(true)}><Menu/></button><div className="search"><Search size={19}/><input ref={input} aria-label="搜索" placeholder={plugs?'搜索插件、独立技能或 MCP…':'搜索技能、功能或关键词…'} value={q} onChange={e=>{if(ai||settings)go('技能库');Q(e.target.value)}}/>{q?<button aria-label="清除" onClick={()=>Q('')}><X size={16}/></button>:<kbd>Ctrl K</kbd>}</div>
 <button className="btn" title="刷新本机技能" disabled={busy} onClick={()=>refresh()}><RefreshCw className={busy?'spin':''}/></button><button className="btn" title="切换主题" onClick={()=>save({dark:!p.dark})}>{p.dark?<Sun/>:<Moon/>}</button></header>
 <section>
 {page==='技能库'&&!q&&<div className="hero"><h1>我的技能库</h1><div className="stats"><b>{all.length-mcp}</b> 个技能 <em/> <button className="pcount" onClick={()=>go("插件管理")}><b>{d.plugins.length}</b> 个插件</button> <em/> <b>{mcp}</b> 项 MCP 服务</div><button onClick={()=>go('智能推荐')}><Sparkles size={16}/>按任务推荐技能<ArrowRight size={15}/></button></div>}
  {plugs?<PluginLibrary {...{d,p,save,match,q,Q,card,api,D,busy,L,refresh,msg,copy,open,toast:item?'':toast}}/>:<>
 <div className="bar"><h2>{page==='技能库'?q?'搜索结果':'全部工具':page}</h2>{!ai&&!lib&&!settings&&<span className="num">{isFlow?flowList.length:shown.length}</span>}<div className="spacer"/>
 {lib&&<button className="primary" onClick={()=>customEdit()}><Plus/>新建提示词</button>}
 {!ai&&!isFlow&&!lib&&!settings&&<><select aria-label="来源筛选" value={group} onChange={e=>H(e.target.value)}>{groups.map(g=><option key={g}>{g}</option>)}</select><div className="switch">{[LayoutGrid,List].map((Icon,k)=><button title={k?'列表视图':'网格视图'} key={k} className={!!p.list===!!k?'selected':''} onClick={()=>save({list:!!k})}><Icon size={16}/></button>)}</div></>}</div>
 {settings?<>{d.audit&&<article className="box"><h3>场景模板检查</h3><p>{d.audit.count} 项工具 · {d.audit.templates} 条模板 · 文档提取 {d.audit.status['文档提取']||0} 项 · 待核对 {d.audit.pending.length} 项</p><small>检查场景名称、调用方式、输入位置、重复内容和已知通用占位。未实际执行这些任务。</small><div className="tags">{d.audit.pending.map(id=><button key={id} onClick={()=>open(get(id))}>{get(id).title} · 待核对</button>)}</div></article>}<article className="box"><h3>本地目录</h3><p>上次扫描 {d.date} · 读取错误 {d.errors} 项 · 累计复制 {p.count||0} 次</p><p>前台每 15 秒检查目录变化，回到页面时重新检查。约每 5 分钟完整扫描一次，也可点击右上方刷新。记录来自 Codex 当前用户环境，特定项目里的技能可能不同。最近使用按复制提示词统计。</p><p>个人资料保存在 %LOCALAPPDATA%\SkillHub。备份包含插件收藏、备注和自定义提示词，请妥善保存。</p><div className="tags"><button onClick={()=>{let a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(p)],{type:'application/json'}));a.download='skillhub.json';a.click();URL.revokeObjectURL(a.href)}}>导出个人资料</button><button onClick={()=>document.getElementById('imp').click()}>恢复备份</button><input type="file" hidden id="imp" accept=".json" onChange={async e=>{try{let v=JSON.parse(await e.target.files[0].text());if(!v||(v.pstars!==undefined&&(!Array.isArray(v.pstars)||!v.pstars.every(x=>typeof x==='string')))||(v.pnotes!==undefined&&(!v.pnotes||typeof v.pnotes!=='object'||Array.isArray(v.pnotes)||!Object.values(v.pnotes).every(x=>typeof x==='string')))||Array.isArray(v)||typeof v!=='object'||!['recent','fav'].every(k=>!(k in v)||Array.isArray(v[k])&&v[k].every(x=>typeof x==='string'))||!Array.isArray(v.custom??[])||!(v.custom??[]).every(x=>typeof x.name==='string'&&typeof x.text==='string'&&typeof x.id==='number')||!['number','undefined'].includes(typeof v.count))throw Error();if(confirm('用备份替换当前个人资料？'))save(v,true)}catch{msg('请使用有效的备份文件')}}}/><button onClick={async()=>{if(confirm('停止服务后需重新启动 Skill Hub。确定停止？')){await queue;await api('stop',{});C(true)}}}>停止服务</button></div></article>
 <article className="box"><h3>上次目录变动</h3><p>{d.changes.join(' · ')||'暂未检测到变化'}</p><button className="link" onClick={()=>go("插件管理")}>进入插件管理 →</button>{d.plugins.map(v=><p key={v.name}>{v.name} · {v.version} · {v.enabled?'已启用':'已停用'}</p>)}</article></>:ai||isFlow?<><article className="box"><h3>{ai?'你想完成什么任务？':'填写需求，生成组合提示词'}</h3><textarea value={need} placeholder="例如，制作一份 Excel 销售数据分析汇报" onChange={e=>N(e.target.value)}/><div className="tags">{['美化现有界面','修复登录报错','Excel 数据汇报','React 性能优化'].map(s=><button key={s} onClick={()=>N(s)}>{s}</button>)}</div><small>本地关键词匹配 · 仅生成提示词，不执行任务</small></article>
 {ai&&need&&!flowList.length&&<p>没有匹配的组合。试试“网站”“报错”“表格”，或在顶部搜索单个技能。</p>}
 <div className="grid2">{flowList.map(flow)}{ai&&suggestions.map(card)}</div></>:lib?<><h3>我的提示词</h3><p>在技能详情里编辑并另存，或新建常用提示词。</p><div className="grid2">{custom.filter(a=>match(a.name+a.text)).map(a=><article key={a.id} className="box"><h3>{a.name}</h3><p>{a.text}</p><div className="row"><button onClick={()=>customEdit(a)}>编辑</button><button title="删除" onClick={()=>confirm('删除这条提示词？')&&save({custom:custom.filter(x=>x.id!==a.id)})}><Trash2 size={16}/></button><button className="link" onClick={()=>copy(a.text)}>复制</button></div></article>)}</div><h3>推荐提示词 · 按场景选择</h3>{shown.map(i=><div className="box" key={i.id}><b>{i.title}</b> <small>{i.quality} · {i.prompts.length} 个场景</small><div className="tags">{!i.prompts.length&&<button onClick={()=>open(i)}>查看说明</button>}{scenarios(i).map((t,n)=><button key={t} onClick={()=>open(i,n)}>{t}</button>)}</div></div>)}</>:shown.length?<div className={'grid '+(p.list?'list':'')}>{shown.map(card)}</div>:<center>{q||group!==groups[0]?'未找到匹配项，请试试更短的关键词。':page==='最近使用'?'复制过提示词的技能会显示在这里。':'点击卡片右上角的星标即可收藏。'}<button className="link" onClick={()=>go('技能库')}>浏览全部工具</button></center>}
 </>}</section></main>
 <dialog ref={dialog} onCancel={()=>I(null)} onClick={e=>{if(e.target===dialog.current)I(null)}}>
 {item&&<div className="modal"><div className="row">{!edit&&<Logo i={item}/>}<h2 className="grow">{edit?'编辑提示词':item.title}</h2>{!edit&&<button className={fav.includes(item.id)?'gold':''} onClick={()=>star(item)}><Star/></button>}<button title="关闭" onClick={()=>I(null)}><X/></button></div>
 {edit?<input className="field" value={edit.name} placeholder="提示词名称" onChange={e=>A({...edit,name:e.target.value})}/>:<><p>{item.desc}</p><code>{item.ref}</code><small> · {item.enabled?'已启用':'未启用'} · {item.group}</small> {item.key==="transformers"&&item.version&&<p>本地 Python 库版本 {item.version} · BGE 中文检索</p>} {item.owner&&<button className="link" onClick={()=>{go('插件管理');Q(item.owner.split('@')[0])}}>查看所属插件</button>}<h3>{item.prompts.length?'选择使用场景':'模板待核对'}</h3>{item.prompts.length?<p>{item.id==='scrapling-official'?'提供允许采集的公开网址、要提取的字段和抓取范围。遇到访问限制时请停止。':item.ref.startsWith('/')?'在支持该命令的 Codex 客户端中核对内容后发送。':''}{item.key==='transformers'?'本机已配置 BGE 中文检索模型。生成或翻译需要另外选择模型。':item.key==='codegraph'?'首次使用请在目标项目中执行 codegraph init 建立索引。':''}{!item.ref.startsWith('/')&&'替换提示词中【】内的内容，再复制到 Codex。'}{item.quality==='文档提取'&&' 这些场景由本地文档匹配，请核对原文。'}</p>:<p>{item.issues?.join('。')}。暂不推荐未经核实的操作，请查看原始说明。</p>}<div className="tags">{scenarios(item).map((x,k)=><button key={x} className={tab===k?'active':''} onClick={()=>open(item,k)}>{x}</button>)}</div></>}
 {(edit||item.prompts.length>0)&&<><textarea aria-label="提示词内容" value={draft} onChange={e=>B(e.target.value)}/><div className="row"><button className="link" disabled={!draft.trim()||edit&&!edit.name.trim()} onClick={add}>{edit?'保存':'另存到提示词库'}</button><button className="primary" disabled={!draft.trim()||!edit&&!item.enabled} onClick={()=>copy(draft,edit?[]:[item.id])}><Copy/>复制提示词</button></div></>}
 {!edit&&<details><summary>原始说明与来源</summary><small>{item.quality} · {item.documents?.length||0} 份随附文档</small>{item.evidence?.map(x=><p key={x}>{x}</p>)}<p>{item.raw}</p>{!!item.documents?.length&&<p>{item.documents.join(' · ')}</p>}<p>{item.path||'Codex MCP 配置'} {item.version}</p>{item.url&&<a href={item.url} target="_blank" rel="noreferrer">查看 GitHub 仓库 ↗</a>}</details>}
 {toast&&<div className="feedback">{toast}</div>}</div>}</dialog>
 {toast&&!item&&<div role="status">{toast}</div>}</div>
}
createRoot(document.getElementById('app')).render(<App/>)

