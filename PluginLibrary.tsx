import React,{useState,useRef,useEffect}from'react'
import{Puzzle,Star,ShieldCheck,Zap,GitBranch,Boxes,FileText,Table,Monitor,Copy,ArrowUpRight,ChevronRight,Power,Clock,Search,Check,X,Link2,Plug,BookOpen,ChevronDown}from'lucide-react'
const marks={superpowers:[Zap,'#e8920c'],github:[GitBranch,'#222938'],'codex-security':[ShieldCheck,'#1665dc'],rea:[Boxes,'#7451d3'],spreadsheets:[Table,'#05976b'],documents:[FileText,'#3868d9'],pdf:[FileText,'#df4c3b'],chrome:[Monitor,'#119778']}
function Mark({v}){const [Icon,color]=marks[v.name]||[Puzzle,'#526c96'];return <span className="icon" style={{backgroundColor:color}}><Icon size={25}/></span>}
export default function PluginLibrary({d,p,save,match,q,Q,card,api,D,busy,L,refresh,msg,copy,open,toast}){
 const [filter,F]=useState('全部'),[status,S]=useState('所有状态'),[id,A]=useState(''),[tab,T]=useState(0),[prompt,B]=useState(''),[note,N]=useState(''),[confirm,K]=useState(false),[pending,W]=useState(false),[sort,R]=useState(false)
 const dialog=useRef(null)
 const all=d.plugins.filter(v=>v.id),plugins=all.filter(v=>!v.built),fav=Array.isArray(p.pstars)?p.pstars:[],notes=p.pnotes||{},entry=all.find(v=>v.id===id)
 const independent=d.items.filter(i=>!i.owner&&i.group!=='MCP'&&i.group!=='系统内置')
 const extra=filter==='独立技能'?independent:q.trim()?d.items.filter(i=>!i.owner):[]
 const others=extra.filter(i=>(status==='所有状态'||i.enabled===(status==='已启用'))&&match([i.id,i.title,i.desc,i.raw,i.url,i.group,i.cat].join(' '))).sort((a,b)=>Number(b.key==='transformers')-Number(a.key==='transformers'))
 const groups={'全部':all,'安装的扩展':plugins,'系统内置':all.filter(v=>v.built),'已收藏':all.filter(v=>fav.includes(v.id))}
 const lookup=x=>d.items.find(i=>i.id===x)
 const list=(groups[filter]||[]).filter(v=>(status==='所有状态'||v.enabled===(status==='已启用'))&&match([v.name,v.title,v.market,v.author,v.label,v.desc,notes[v.id],...v.servers,...v.skills.map(x=>x+' '+lookup(x)?.title)].join(' '))).slice()
 list.sort((a,b)=>sort?a.title.localeCompare(b.title):Number(a.built)-Number(b.built)||Number(fav.includes(b.id))-Number(fav.includes(a.id)))
 useEffect(()=>{if(entry&&!dialog.current.open)dialog.current.showModal();if(!entry)dialog.current.close()},[id,!!entry])
 function select(v){T(0);B(v.prompts[0]||'');K(false);N(typeof notes[v.id]==='string'?notes[v.id]:'');A(v.id)}
 function close(){if(!pending){A('');K(false)}}
 function star(v){let on=fav.includes(v.id);return <button title={on?'取消收藏插件':'收藏插件'} className={'btn '+(on?'gold':'')} onClick={e=>{e.stopPropagation();save({pstars:on?fav.filter(x=>x!==v.id):[v.id,...fav]})}}><Star fill={on?'currentColor':'none'}/></button>}
 function head(v){return <div className="row"><Mark v={v}/><div className="grow"><b className="title">{v.title}</b><span className="meta">{v.built?'系统内置':'安装的扩展'} · {v.version||'版本未知'}</span></div>{star(v)}</div>}
 function flag(v){return <span className={'flag '+(v.enabled?'live':'')}><i/>{v.enabled?'已启用':'已停用'}</span>}
 async function change(){
  W(true);L(true)
  try{let next=await api('plugin-state',{id,enabled:!entry.enabled});D(next);msg('已验证新状态，请新建 Codex 对话加载')}
  catch{await refresh(false);msg('无法确认变更，请核对当前状态和配置权限')}
  finally{W(false);L(false);K(false)}
 }
 return <div className="pl">
 <div className="pl-top"><div><h1>插件管理</h1><p>已安装 {all.length} 个插件，{all.filter(v=>v.enabled).length} 个已启用</p></div>
 <button className="link" onClick={()=>R(!sort)}>{sort?'按名称排序':'扩展优先'}<ChevronDown size={15}/></button></div>
 <div className="filters"><div>{Object.entries({...groups,独立技能:independent}).map(([k,a])=><button key={k} className={k===filter?'active':''} onClick={()=>F(k)}>{k} {a.length}</button>)}</div><select value={status} aria-label="插件状态" onChange={e=>S(e.target.value)}>{['所有状态','已启用','已停用'].map(s=><option key={s}>{s}</option>)}</select></div>
 {!list.length&&!others.length&&<center>{!all.length?'请刷新以载入插件目录':filter==='已收藏'&&!groups[filter].length?'点击插件右上角的星标即可收藏。':'当前条件下没有插件。'}<button className="link" onClick={()=>{Q('');F('全部');S('所有状态')}}>清除筛选</button></center>}
 <div className="grid">{list.map(v=><article key={v.id} className="card pc" onClick={()=>select(v)}>{head(v)}<p>{v.desc}</p>
 <div className="cap">{v.skills.length>0&&<span><BookOpen size={13}/>{v.skills.length} 个技能</span>}{v.servers.length>0&&<span><Plug size={13}/>{v.servers.length} 项 MCP</span>}{!v.servers.length&&!v.skills.length&&<span>{v.label}</span>}</div>
 <div className="actions">{flag(v)}<button aria-label={'管理 '+v.title} onClick={()=>select(v)}>查看与管理<ChevronRight size={15}/></button></div></article>)}</div>
 {!!others.length&&<><div className="bar"><h2>{filter==='独立技能'?'独立技能':'其他匹配工具'}</h2><span className="num">{others.length}</span></div>
 <p style={{marginBottom:16,color:'var(--sub)'}}>独立技能和 MCP 服务单独登记，不计入插件数量。点击卡片查看用法。</p>
 <div className="grid">{others.map(card)}</div></>}
 <details className="box"><summary>插件变动记录 · 最近 30 条</summary>{d.history?.length?d.history.map((x,k)=><p key={k}>{x}</p>):<p>首次扫描后将记录新增、移除、版本及状态变化。</p>}</details>
 <dialog ref={dialog} onCancel={e=>{e.preventDefault();close()}} onClick={e=>{if(e.target===dialog.current)close()}}>
 {entry&&<div className="modal"><button className="pc-close" title="关闭插件详情" onClick={close}><X size={20}/></button>{head(entry)}<p>{entry.desc}</p>
 <div className="pc-status">{flag(entry)}{entry.editable?<button className="link" disabled={busy} onClick={()=>K(!confirm)}><Power size={15}/>{busy?(pending?'更新中…':'正在刷新…'):(entry.enabled?'停用插件':'启用插件')}</button>:<small>由 Codex 管理 · 只读</small>}</div>
 {confirm&&<div className="warning"><b>确认{entry.enabled?'停用':'启用'} {entry.title}？</b><p>将更改当前用户的 Codex 插件设置，影响此插件提供的技能和服务。已打开的会话可能需要重启。</p><div className="row"><button disabled={pending} onClick={()=>K(false)}>取消</button><button className="primary" disabled={pending||busy} onClick={change}>{pending?'正在核实…':'确认更改'}</button></div></div>}
 {toast&&<div className="feedback">{toast}</div>}
 <dl>{[['开发者',entry.author||'未声明'],['插件市场',entry.market],['插件标识',entry.id]].map(([k,v])=><div key={k}><dt>{k}</dt><dd>{v}</dd></div>)}</dl>
 <h3>关联工具</h3>
 <div className="tags">{[...entry.skills,...entry.mcp].map(lookup).filter(Boolean).map(i=><button key={i.id} onClick={()=>{dialog.current.close();A('');open(i)}}>{i.group==='MCP'?'MCP · ':''}{i.title}<ChevronRight size={13}/></button>)}
 {entry.servers.filter(x=>!entry.mcp.includes('mcp:'+x)).map(x=><small key={x}>MCP · {x}（当前未列出）</small>)}
 {!entry.skills.length&&!entry.servers.length&&<small>未检测到独立技能或 MCP 服务。</small>}</div>
 <h3>推荐提示词</h3>{!entry.prompts.length?<p>没有通过核对的场景，请查看下方插件来源。</p>:<><div className="tags">{(entry.labels||[]).map((x,k)=><button key={x} className={k===tab?'active':''} onClick={()=>{T(k);B(entry.prompts[k])}}>{x}</button>)}</div>
 <textarea aria-label="插件提示词" value={prompt} onChange={e=>B(e.target.value)}/><div className="row"><button className="link" disabled={!prompt.trim()} onClick={()=>{save({custom:[{name:entry.title+' · '+entry.labels[tab],text:prompt,id:Date.now()},...p.custom||[]]});msg('已保存到提示词库')}}>另存到提示词库</button><button className="primary" disabled={!prompt.trim()||!entry.enabled} onClick={()=>copy(prompt)}><Copy/>复制提示词</button></div></>}
 <h3>我的备注</h3><textarea aria-label="插件备注" placeholder="常用项目、操作习惯或配置提醒…" value={note} onChange={e=>N(e.target.value)}/><button className="link" onClick={()=>{save({pnotes:{...notes,[id]:note}});msg('备注已保存')}}>保存备注</button>
 <details><summary>来源与本地路径</summary><p>{entry.raw}</p><p>{entry.path||'未找到本地清单'}</p>{entry.path&&<button className="link" onClick={()=>copy(entry.path)}>复制路径</button>} {entry.url&&<a href={entry.url} target="_blank" rel="noreferrer">项目主页 ↗</a>}</details></div>}</dialog>
 </div>
}

