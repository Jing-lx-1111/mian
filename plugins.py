import json,os,re
from pathlib import Path
from urllib.parse import urlsplit

catalog={
'superpowers':('软件开发','拆解需求、制定开发计划，按测试和审查结果推进交付。','先梳理目标和验收条件，再给出分步实施计划。暂不写代码。','使用测试驱动开发，记录失败用例、修复过程和最终测试结果。'),
'github':('代码协作','查看 GitHub 仓库、提交、议题与拉取请求，梳理协作进度。','根据我提供的仓库链接，整理近期提交、未处理的议题和阻塞项。','阅读指定 PR，按文件解释变更、测试情况及待确认项。不要发布评论。'),
'codex-security':('安全审查','整理安全策略、已知问题和补丁验证记录。','根据现有报告，整理风险等级、责任模块与修复进度。','核对已有补丁与回归测试，标明缺少的验证证据。'),
'rea':('软件分析','分析获授权软件的行为和结构，辅助理解版本之间的变化。','根据我提供的自有应用资料，解释模块职责和数据流。','对照两个版本的公开说明和测试结果，列出行为变化和兼容性影响。'),
'documents':('办公文档','编辑 Word 文档，整理段落、表格和分页。','将材料整理为带分级标题的 Word 文档。','保留原文，另存排版修订版并检查分页。'),
'pdf':('办公文档','阅读、提取和制作 PDF，核对页面内容。','按页总结附件并标出引用页码。','提取表格并标记无法确认的数字。'),
'spreadsheets':('办公文档','处理 Excel 表格、公式、图表与数据分析。','分析表格缺失值与异常项，保留原始数据。','新增汇总页，用公式计算指标并制作趋势图。'),
'presentations':('办公文档','制作与编辑汇报演示文稿。','按目标听众梳理演示文稿大纲。','制作可编辑 PPT，检查文字溢出并附数据出处。'),
'template-creator':('办公文档','提取现有文档的格式和布局，制作可复用模板。','提炼示例文件的版式规范。','将样稿中的项目内容替换为可填写的占位符。'),
'plan':('规划','在实施前澄清需求、比较方案，记录关键决策。','先提出最重要的澄清问题，再给出计划。','比较两种方案的成本与限制，形成决策清单。'),
'visualize':('可视化','使用图表和示意图解释数据、过程与关系。','把流程整理为图示，突出关键决策点。','根据数据选择合适的图表并解释趋势。'),
'chrome':('浏览器','在 Chrome 中查看网页和处理浏览任务。','在 Chrome 中阅读指定页面并总结要点。','比较指定页面上的选项，保留来源链接。'),
'browser':('浏览器','使用浏览器查看和核对页面内容。','打开指定网页，整理可见信息。','检查页面的导航和主要操作入口。'),
'computer-use':('电脑操作','在桌面应用和浏览器中完成可见界面操作。','查看当前应用界面并说明下一步操作。','检查指定页面的布局与操作路径，只记录问题。'),
'unified-computer-use':('电脑操作','提供桌面与浏览器之间的界面操作服务。','读取指定应用的可见内容并归纳。','对照两个界面的可见信息，列出差异。'),
'codex-app-tools':('效率工具','提供 Codex 会话与桌面自动化相关能力。','整理当前任务进展，区分已完成与待办。','拟定周期性提醒方案，暂不创建。')}
def js(path):
 try:
  obj=json.loads(path.read_text('utf-8-sig'))
  if isinstance(obj,dict):return obj
 except (OSError,ValueError):pass
 return {}
def record(a):
 n,m,v,uid=[a.get(k) or '' for k in ('name','marketplaceName','version','pluginId')]
 home=Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))
 base=home/'plugins/cache'/m/n/v
 info=js(base/'.codex-plugin/plugin.json')
 ui=info.get('interface') or {}
 title=ui.get('displayName') or {'codex-app-tools':'Codex App Tools','unified-computer-use':'Unified Computer Use'}.get(n,n)
 author=info.get('author') or {}
 dev=ui.get('developerName') or (author.get('name') if isinstance(author,dict) else str(author))
 built=m in ('openai-bundled','openai-primary-runtime')
 label,desc,x,y=catalog.get(n,('其他',info.get('description') or '查看插件说明和关联工具。','先根据插件说明，解释适用条件、前置要求和功能。','结合目标给出实施方案，先不执行。'))
 registry=info.get('mcpServers',{})
 if isinstance(registry,str):
  path=(base/registry).resolve()
  registry=js(path) if path.is_relative_to(base.resolve()) else {}
 names=list((registry.get('mcpServers') or {}).keys()) if isinstance(registry,dict) and isinstance(registry.get('mcpServers'),dict) else []
 url=''
 for link in [info.get('homepage'),info.get('repository'),ui.get('websiteURL')]:
  if isinstance(link,str) and re.fullmatch(r'https://[\w.-]+(?:/[^?#\s]*)?',link):
   url=link;break
 configurable=bool(not built and a.get('installPolicy')=='AVAILABLE' and re.fullmatch(r'[\w-]+@[\w-]+',uid))
 return dict(id=uid,name=n,title=title,author=dev or ('OpenAI' if built else ''),market=m,built=built,version=info.get('version') or v,enabled=a['enabled'],editable=configurable,desc=desc,label=label,url=url,servers=names,raw=info.get('description') or '',path=str(base) if base.is_dir() else '',prompts=['请使用 '+title+' 插件，针对【填写任务或提供材料】，'+t for t in (x,y,'列出需要我提供的输入和可验证的完成标准，先不执行操作。')])
def switch(rpc,uid,old,target):
 r=rpc(2,'config/read',{'includeLayers':True})
 u=next(x for x in r['layers'] if x['name']['type']=='user')
 conf=u['config'].get('plugins',{}).get(uid,{})
 if conf.get('enabled') is not old or not u.get('version'):raise ValueError('stale')
 result=rpc(3,'config/value/write',dict(keyPath='plugins.'+uid+'.enabled',mergeStrategy='replace',value=target,expectedVersion=u['version']))
 if result.get('status')!='ok':raise ValueError('overridden')

