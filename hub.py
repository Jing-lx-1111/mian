import json,os,sys,subprocess,shutil,time,sqlite3,threading,webbrowser,urllib.request,hashlib,functools
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
DB=Path(os.environ.get('LOCALAPPDATA',Path.home()))/'SkillHub'/'hub.sqlite'
DB.parent.mkdir(exist_ok=True)
def sql(q,*args):
 with sqlite3.connect(DB) as c:
  c.execute("CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY,v TEXT)")
  return c.execute(q,args).fetchall()
def get(k,d=None):
 a=sql('select v from kv where k=?',k)
 return json.loads(a[0][0]) if a else d
def put(k,v):
 sql('insert or replace into kv values(?,?)',k,json.dumps(v,ensure_ascii=False))
def run(*args):
 return json.loads(subprocess.check_output(args,timeout=30,creationflags=0x080000,stderr=subprocess.DEVNULL))
import plugins as pm
import sync_catalog as sync
import scenarios
def discover(change=None):
 exe=shutil.which("codex.exe")
 if not exe:
  path=subprocess.check_output(['powershell.exe','-NoProfile','-Command','(Get-AppxPackage OpenAI.Codex).InstallLocation'],creationflags=0x080000).decode().strip()
  exe=str(Path(path)/'app/resources/codex.exe')
 p=subprocess.Popen([exe,'app-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,encoding='utf8',creationflags=0x080000)
 def rpc(i,m,v):
  print(json.dumps(dict(jsonrpc="2.0",id=i,method=m,params=v)),file=p.stdin,flush=True)
  for line in p.stdout:
   a=json.loads(line)
   if a.get('id')==i:return a['result']
  raise RuntimeError('Codex unavailable')
 timer=threading.Timer(40,p.kill);timer.start()
 try:
  rpc(1,"initialize",{"clientInfo":{"name":"skill_hub","version":"1.0.0"}})
  print('{"jsonrpc":"2.0","method":"initialized"}',file=p.stdin,flush=True)
  if change:
   pm.switch(rpc,*change);return
  d=rpc(2,"skills/list",{"cwds":[str(ROOT)],"forceReload":True})["data"][0]
 finally:
  timer.cancel();p.stdin.close()
  try:p.wait(timeout=3)
  except subprocess.TimeoutExpired:p.kill()
 return d,run(exe,'plugin','list','--json')['installed'],run(exe,'mcp','list','--json')
def load_guide():
 guide={}
 for row in Path('guide.txt').read_text('utf8').splitlines():
  if row.startswith('#'):cat=row[1:];continue
  k,t,s=row.split(' ',2)
  guide[k]=(cat,t.replace('_',' '),*s.partition('|')[::2])
 return guide
flows="""网站从零开发|网站 官网 网页 网站开发 前端 建站 落地页 电商 商城 SaaS 后台 设计 UI React|brainstorming ui-ux-pro-max design-taste-frontend vercel-react-best-practices impeccable|确定用户与转化目标，给出版式与配色，再实现响应式页面。仅在使用 React 时应用其性能规范。检查手机和桌面布局。
界面改版|美化 改版 重新设计 界面 优化 样式 精致 高级 配色 视觉 动效|ui-ux-pro-max design-taste-frontend impeccable|先指出影响使用的三个视觉问题，再按优先级优化。保留交互和数据绑定，核对焦点和对比度。
排查与修复 Bug|bug 报错 出错 错误 崩溃 调试 故障 闪退 修复 异常|codegraph systematic-debugging test-driven-development verification-before-completion|追踪调用链并复现问题，记录根因，补充回归测试后最小化修复，报告测试结果。
数据分析与汇报|excel 表格 数据 分析 图表 ppt 汇报 报表 幻灯片 演示 销售|spreadsheets visualize presentations|检查数据口径、缺失值和异常值，汇总关键指标并作图。制作汇报稿，每页标注来源。
功能开发|开发 项目 新功能 软件 需求 程序 系统 增加功能|brainstorming codegraph writing-plans test-driven-development verification-before-completion|明确验收标准，检查关联模块，分步实现并运行测试。交付改动清单与遗留问题。
整理办公资料|文档 pdf word 合同 摘要 排版 报告|pdf documents|从原件提取要点和页码，整理成带目录的可编辑文档，核对数字与分页。
React 性能优化|性能 慢 卡顿 next.js 渲染 react 加载 提速|codegraph vercel-react-best-practices vercel-composition-patterns|建立性能基线，定位渲染瓶颈，逐项调整并比较同条件测量结果。
代码审查|代码审查 review 代码质量 重构|codegraph requesting-code-review verification-before-completion|检查变更影响、接口兼容性和测试缺口，按严重度列出文件与证据，先不改代码。
创建新技能|创建技能 skill 自定义技能 编写技能|skill-creator writing-skills|提炼使用条件、输入、输出与例外，先检查重名，再编写并用正反例测试。
安全修复复核|安全 加固 补丁 依赖告警|assess-patch-risk propose-security-hardening verify-fix|基于提供的已知问题和补丁，检查兼容性与防护配置，用回归测试核对修复情况。"""
urls={'scrapling-official':'D4Vinci/Scrapling','scrapling':'D4Vinci/Scrapling','transformers':'huggingface/transformers','Superpowers':'obra/superpowers','Taste':'Leonxlnx/taste-skill','Vercel':'vercel-labs/agent-skills','Codex Security':'openai/codex-security','codegraph':'colbymchenry/codegraph','impeccable':'pbakaus/impeccable','ui-ux-pro-max':'nextlevelbuilder/ui-ux-pro-max-skill'}
lock=threading.RLock()
def scan():
 with lock:
  guide=load_guide()
  entries=scenarios.catalog()
  approved=json.loads(Path('approved.json').read_text('utf8'))
  d,plugins,services=discover()
  plugins=[pm.record(a) for a in plugins]
  plugins.sort(key=lambda a:(a['built'],a['name']!='superpowers',a['name']!='github',a['name']))
  versions={a['name']:a['version'] for a in plugins}
  items=[]
  for a in d['skills']+[dict(name=x['name'],enabled=x['enabled'],scope='MCP') for x in services]:
   name=a['name'];k=name.split(':')[-1].lower();m=a['scope']=='MCP'
   plugin=(a.get('pluginId') or '').split('@')[0]
   group='MCP' if m else 'Superpowers' if name.startswith('superpowers:') else 'Codex Security' if name.startswith('codex-security:') else 'Taste' if k.startswith('taste-') or k=='design-taste-frontend' else 'Vercel' if k.startswith('vercel-') or k in ('web-design-guidelines','deploy-to-vercel','writing-guidelines') else plugin or ('系统内置' if a['scope']=='system' else '独立技能')
   c,t,s,b=guide.get(k,('其他',name,a.get('description') or '本地 MCP 服务',''))
   source=urls.get(group,urls.get(k,''))
   ref=(name+' MCP 服务' if m else '$'+name)
   path=a.get('path','');v=versions.get(plugin,'')
   if name=='transformers' and not plugin:v=sync.transformers_version()
   if name=='visualize:visualize':t='交互可视化';s='在对话中制作可以筛选、调参和探索关系的交互工具。'
   if ('mcp:'+name if m else name) not in entries:
    c,t,s,source='其他',name,a.get('description') or '本地 MCP 服务',''
   sig=hashlib.sha256(Path(path).read_bytes()).hexdigest() if path and Path(path).is_file() else ''
   items.append(dict(owner=a.get('pluginId'),id=('mcp:' if m else '')+name,key=k,title=t,cat=c,desc=s,raw=a.get('description',''),path=path,group=group,version=v,enabled=a['enabled'],ref=ref,url='https://github.com/'+source if source else '',sig=sig))
   scenarios.enrich(items[-1],entries,approved)
  priority='scrapling-official ui-ux-pro-max design-taste-frontend impeccable codegraph using-superpowers vercel-react-best-practices spreadsheets presentations imagegen skill-manager systematic-debugging documents'.split()
  items.sort(key=lambda x:priority.index(x['key']) if x['key'] in priority else 100+list(guide).index(x['key']) if x['key'] in guide else 999)
  old=get('data',{});prev={i['id']:i for i in old.get('items',[])}
  changes=[]
  for x in items:
   before=prev.pop(x['id'],None)
   if old and x!=before:changes.append(('更新 ' if before else '新增 ')+x['title'])
  changes+=['移除 '+x['title'] for x in prev.values()]
  packs=[]
  for f in flows.splitlines():
   title,words,keys,body=f.split('|')
   seq=[next((i for i in items if i['key']==k and i['enabled']),None) for k in keys.split()]
   packs.append(dict(title=title,words=words,ids=[i['id'] for i in seq if i],missing=[k for k,i in zip(keys.split(),seq) if not i],body=body))
  for plug in plugins:
   plug['skills']=[x['id'] for x in items if x['owner']==plug['id']]
   plug['mcp']=[x['id'] for x in items if x['group']=='MCP' and x['key'] in plug['servers']]
   tools=[x for x in items if x['id'] in plug['skills']+plug['mcp'] and x['prompts'] and x['enabled']]
   if tools:
    samples=[(x['labels'][j],x['prompts'][j]) for j in range(8) for x in tools if j<len(x['labels'])]
    chosen=dict()
    for label,prompt in samples:
     if len(chosen)>=6:break
     chosen.setdefault(label,prompt)
    plug['labels']=list(chosen);plug['prompts']=list(chosen.values())
   else:
    plug['labels']={'browser':['网页摘要','导航检查'],'chrome':['阅读网页','比较页面'],'codex-app-tools':['会话进度','提醒方案']}.get(plug['name'],[])
    plug['prompts']=plug['prompts'][:len(plug['labels'])]
    if plug['labels']:
     label,act={'browser':('页面对照','并列整理两个页面的重要差异和来源链接。'),'chrome':('表格摘录','将可见表格整理成列名和数据行，标出未加载内容。'),'codex-app-tools':('时间换算','读取本地时区，把指定时刻换算为本地时间。')}[plug['name']]
     plug['labels'].append(label)
     plug['prompts'].append('请使用 '+plug['title']+' 插件，针对【'+('时间与来源时区' if plug['name']=='codex-app-tools' else '目标网址')+'】，'+act)
  previous={x['id']:x for x in old.get('plugins',[]) if 'id' in x}
  events=[]
  if previous:
   for plug in plugins:
    before=previous.pop(plug['id'],None)
    if not before:events.append('新增 '+plug['title'])
    elif before['enabled']!=plug['enabled']:events.append(('启用 ' if plug['enabled'] else '停用 ')+plug['title'])
    elif before['version']!=plug['version']:events.append(plug['title']+' '+before['version']+' → '+plug['version'])
   events+=['移除 '+x['title'] for x in previous.values()]
  history=([time.strftime('%m-%d %H:%M')+'  '+x for x in events]+old.get('history',[]))[:30]
  result=dict(history=history,items=items,flows=packs,plugins=plugins,date=time.strftime('%Y-%m-%d %H:%M:%S'),changes=changes or old.get('changes',[]),errors=len(d['errors']))
  result['audit']=scenarios.audit(items)
  result['revision']=sync.revision(result)
  put('watch',dict(stamp=sync.stamp(result),scanned=time.time(),revision=result['revision']))
  put('data',result)
  return result
if __name__=='__main__' and ('list' in sys.argv or 'refresh' in sys.argv):
 data=get('data') if 'list' in sys.argv else None
 data=data or scan()
 for i in data['items']:
  if i['enabled']:print(i['ref'],i['title'],i['desc'])
 for x in data['plugins']:print('插件',x.get('title',x['name']),x['version'],'已启用' if x['enabled'] else '已停用',x.get('desc',''),x.get('skills',[]))
 for f in data['flows']:print(f['title'],f['ids'],f['body'])
 sys.exit()
import uvicorn
from fastapi import HTTPException
from fastapi import FastAPI,Request
from fastapi.responses import FileResponse,JSONResponse
PORT=48627
url=f'http://127.0.0.1:{PORT}'
app=FastAPI(openapi_url=None,docs_url=None,redoc_url=None)
@app.middleware('http')
async def local(req:Request,call_next):
 if req.headers.get('host')!=url.split('//')[1] or req.headers.get('origin',url)!=url or req.headers.get('sec-fetch-site')=='cross-site' or (req.method=='POST' and req.headers.get('x-hub')!='1'):return JSONResponse({},403)
 r=await call_next(req)
 r.headers['Content-Security-Policy']="default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'"
 r.headers['Cache-Control']='no-store'
 return r
@app.get('/data')
def read():
 return dict(data=get('data') or scan(),prefs=get('prefs',{}))
@app.post('/sync')
def check_catalog(body:dict):
 with lock:
  data=get('data',{})
  state=get('watch',{})
  if not data.get('revision') or state.get('revision')!=data['revision'] or time.time()-state.get('scanned',0)>300 or sync.stamp(data)!=state.get('stamp'):
   data=scan()
  if data['revision']==body.get('revision'):return {'date':data['date']}
  return {'data':data}
@app.post('/refresh')
def reload():return scan()
@app.post('/plugin-state')
def state(body:dict):
 with lock:
  uid=body.get('id')
  target=body.get('enabled')
  entry=next((x for x in get('data',{}).get('plugins',[]) if x.get('id')==uid),None)
  if not entry or not entry.get('editable') or type(target)!=bool or entry['enabled']==target:
   raise HTTPException(409,'不可修改或状态已变化')
  try:
   discover((uid,entry['enabled'],target))
   result=scan()
   if not any(x['id']==uid and x['enabled']==target for x in result['plugins']):raise ValueError()
   return result
  except Exception:
   raise HTTPException(409,'请刷新并核对实际状态')
@app.post('/save')
def save(p:dict):
 put('prefs',p);return True
@app.post('/stop')
def stop():
 server.should_exit=True
 return True
@app.get('/')
def home():return FileResponse('index.html')
@app.get('/{name}')
def asset(name:str):
 if name in ['app.js','style.css','vista.svg','logo.svg']:return FileResponse(name)
 return JSONResponse({},404)
if __name__=='__main__':
 try:
  with urllib.request.urlopen(url+'/logo.svg',timeout=2) as r:
   if r.read()==Path('logo.svg').read_bytes():webbrowser.open(url)
   sys.exit()
 except OSError:pass
 server=uvicorn.Server(uvicorn.Config(app,host='127.0.0.1',port=PORT,log_config=None,access_log=False))
 if 'silent' not in sys.argv:threading.Timer(0.8,webbrowser.open,args=(url,)).start()
 server.run()


