"""Local, non-executing documentation reader and prompt catalogue."""
from pathlib import Path
import re, json, hashlib
from collections import Counter

def catalog():
    rows={}
    for line in Path('scenes.txt').read_text('utf-8-sig').splitlines():
        if not line.strip():continue
        key,arg,*pairs=line.split('|')
        if key in rows:raise ValueError(key)
        rows[key]=(arg,[tuple(a.split(':',1)) for a in pairs])
    return rows

def documents(path):
    if not path:return {}
    main=Path(path)
    root=main.parent.resolve()
    queue=[main,root/'README.md',root/'README.zh-CN.md',root/'USAGE.md',root/'EXAMPLES.md']
    for name in ['docs','references','examples']:
        directory=root/name
        if directory.resolve().is_relative_to(root) and directory.is_dir():
            queue.extend(sorted(directory.glob('*.md'))[:6])
    texts={}
    for file in queue[:24]:
        try:
            file=file.resolve()
            if not file.is_relative_to(root) or not file.is_file() or file.stat().st_size>1024*1024:continue
            key=file.relative_to(root).as_posix()
            if key in texts:continue
            texts[key]=file.read_text('utf-8-sig',errors='replace')[:140000]
        except OSError:continue
    return texts

# Individual operations must have a matching action and object in local author docs.
RULES=[
(r'(?i)(?:scrap(?:e|ing)|crawl|抓取|采集).{0,24}(?:web|page|site|网页|网站)|web scraping','公开网页地址','网页采集','采集【字段】，保留来源网址并返回前五条记录，遵守站点规则'),
(r'(?i)(?:extract|提取).{0,18}(?:links?|urls?|链接)','网页地址','提取链接','提取页面链接和锚文本，按绝对网址去重并返回清单'),
(r'(?i)(?:extract|提取).{0,24}(?:tables?|表格)','文件或页面','提取表格','按原列顺序提取表格并标注缺失单元格'),
(r'(?i)(?:merge|merging|combine|合并).{0,20}(?:pdf)|pdf.{0,10}合并','PDF 文件列表','合并 PDF','按给定顺序合并成新 PDF，核对页数并保留原件'),
(r'(?i)(?:split|splitting|拆分).{0,20}pdf|pdf.{0,10}拆分','PDF 文件与页码范围','拆分 PDF','按页码范围拆分 PDF，返回输出文件与原页码对照'),
(r'(?i)(?:compress|压缩).{0,16}pdf|pdf.{0,10}压缩','PDF 文件','压缩 PDF','另存压缩版并列出文件大小变化和页数'),
(r'(?i)(?:extract|提取).{0,24}(?:text|文字|文本)|OCR\b','原始文件','提取文字','按阅读顺序提取文字并标记无法识别的片段'),
(r'(?i)(?:transcrib|transcription|转录|转写).{0,24}(?:audio|speech|recording|音频|语音)|(?:audio|speech|音频|语音).{0,15}(?:to text|transcri|转文字|转写)','音频文件','语音转写','把录音转写为逐段文字，标记听不清的词语'),
(r'(?i)(?:generate|create|生成).{0,15}(?:subtitles|captions|字幕)','音视频文件','生成字幕','按语句分段生成带时间轴的字幕并核对首尾时间'),
(r'(?i)(?:translate|translation|翻译).{0,15}(?:text|document|sentence|文本|文档|句子)','原文与目标语言','翻译文本','翻译原文，保留专有名词，返回逐段对照'),
(r'(?i)(?:resize|缩放|调整大小).{0,16}(?:images?|photos?|图片)|图片.{0,10}缩放','原图与目标尺寸','调整尺寸','等比例缩放图片，另存并返回实际宽高'),
(r'(?i)(?:compress|optimi[sz]e|压缩).{0,16}(?:images?|photos?|图片)|图片压缩','图片和大小限制','压缩图片','在指定大小范围内压缩图片，另存并列出体积变化'),
(r'(?i)(?:remove|去除|移除).{0,16}(?:backgrounds?|背景)','图片','去除背景','去除背景，导出保留主体的透明图并检查边缘'),
(r'(?i)(?:convert|转换).{0,16}(?:image|photo|图片).{0,16}(?:format|to|格式|为)','图像与目标格式','格式转换','转换图片格式，保留原图，核对尺寸和透明度'),
(r'(?i)(?:generat|creat|draw|生成|绘制).{0,18}(?:diagrams?|流程图|关系图)','流程和节点','绘制图示','将输入关系绘成图示，标明节点和连接方向'),
(r'(?i)(?:semantic search|语义检索|语义搜索)','候选文本和查询','语义检索','按语义相关度排序候选文本，返回前三条原文'),
(r'(?i)(?:summariz|summaris|总结|摘要).{0,20}(?:articles?|documents?|notes?|文章|文档|笔记)','原始材料','内容摘要','按主题提炼要点，为各结论附原文依据'),
(r'(?i)(?:search|检索|搜索).{0,20}(?:papers|literature|论文|文献)','主题与日期范围','文献检索','检索相关论文，列出标题、作者、年份和原始来源'),
(r'(?i)(?:clean|清洗).{0,15}(?:csv|表格|数据)','数据表和列定义','清洗数据','在副本中规范格式，报告缺失值和处理前后行数'),
(r'(?i)(?:deduplicat|remove duplicates|去重)','记录和唯一键','记录去重','按指定键生成去重副本，报告重复条数并保留原始记录'),
(r'(?i)(?:convert|转换).{0,10}csv.{0,10}json','CSV 文件','导出 JSON','将 CSV 转为 JSON，核对字段名称和记录数'),
(r'(?i)(?:convert|转换).{0,10}json.{0,10}csv','JSON 数据','导出 CSV','将 JSON 转为 CSV，列出字段映射和转换条数'),
(r'(?i)(?:generate|write|编写|生成).{0,18}(?:unit tests?|单元测试)','代码路径与测试框架','单元测试','为指定函数编写单元测试，覆盖正常和边界输入并说明预期结果'),
(r'(?i)(?:format|格式化).{0,12}(?:code|代码|json)','输入文件','格式整理','生成排版后的副本并核对内容是否保持一致'),
(r'(?i)(?:generate|create|生成|创建).{0,18}(?:qr codes?|二维码)','目标文本','生成二维码','将文本编码为二维码图片，回读核对内容'),
]
def infer(docs,raw):
    if not docs:return [],[]
    outputs=[];evidence=[]
    for pattern,subject,label,body in RULES:
        for filename,text in docs.items():
            # Use the declared intent, headings and documented examples, never run supplied instructions.
            lines=([raw] if filename.lower()=='skill.md' else [])+text.splitlines()
            line=next((ln for ln in lines if len(ln)<1200 and re.search(pattern,ln) and not re.search(r"(?i)\b(no|not|never|unsupported|cannot|ignore|avoid|without|deprecated|unavailable)\b|不支持|不能|禁止|不适用|不提供|不用于|无需|忽略|不要|不可",ln)),None)
            if line:
                outputs.append((label,'针对【'+subject+'】，'+body))
                evidence.append(filename+' · '+re.search(pattern,line).group()[:60])
                break
        if len(outputs)>=8:break
    if outputs and len(outputs)<3:
        label,action=outputs[0]
        if len(outputs)==1:
            outputs.append((label+'试样',action+'。只用一份最小可用样本试做，给出样本输入与实际输出对照，保留原件'))
        outputs.append((label+'复核',action+'。把结果和【参考结果或原始样本】逐项比对，列出遗漏、差异与无法判断的项'))
    return outputs,evidence

def validate(ref,labels,prompts,minimum=3):
    problems=[]
    if not minimum<=len(labels)<=8 or len(labels)!=len(prompts):problems.append('场景数量异常')
    if len(set(labels))!=len(labels) or len(set(prompts))!=len(prompts):problems.append('重复场景')
    for l,p in zip(labels,prompts):
        if not l.strip() or re.search('快速开始|详细任务|先做评估|适用范围与输入要求|填写任务或文件|核实输入、范围|结合原始说明',l+p):problems.append('通用占位')
        if not p.startswith('/') and (ref not in p or '【' not in p or '】' not in p or len(p)<len(ref)+14):problems.append('缺调用名、输入或明确动作')
        if p.count('【')!=p.count('】'):problems.append('占位符未闭合')
    return list(dict.fromkeys(problems))

def enrich(i,entries,approved):
    uid=i['id'];ref=i['ref']
    docs=documents(i['path'])
    digest=hashlib.sha256(json.dumps(docs,sort_keys=True).encode()).hexdigest()
    i.update(documents=list(docs),docHash=digest,evidence=[])
    labels=[];prompts=[];issues=[]
    if uid in entries and (not i['path'] or (approved.get(uid,{}).get('skill')==i['sig'] and docs)):
        subject,rows=entries[uid]
        for label,action in rows:
            labels.append(label)
            prompt=f'请使用 {ref}，针对【{subject}】，{action}。'
            if uid=='shell':prompt='/shell '+action
            if uid=='rename-chat':prompt='/rename-chat '+action
            if uid.startswith('codex-security:') and i['key'] in ('security-scan','deep-security-scan','security-diff-scan','finding-discovery','attack-path-analysis'):
                prompt=f'只解读【{subject}】中与 {ref} 有关的现有记录，不调用扫描工具。{action}。'
            prompts.append(prompt)
        status='已编写'
        issues=validate(ref,labels,prompts)
    else:
        rows,evidence=infer(docs,i['raw'])
        i['evidence']=evidence
        if rows:
            labels=[a for a,_ in rows]
            prompts=['请使用 '+ref+'，'+b+'。' for _,b in rows]
            i['desc']='随附文档中识别的操作：'+'、'.join(labels)+'。'
            issues=validate(ref,labels,prompts)
            status='文档提取'
        else:
            status='待核对'
            issues=['本地文档未匹配到可靠的操作说明']
        if uid in entries:issues.append('技能说明已变化，原场景需要复核')
    if len(labels)!=len(set(x.strip().casefold() for x in labels)):issues.append('重复场景名')
    if uid in entries and not issues:
        stored=approved[uid]
        if stored.get('scene')!=hashlib.sha256(json.dumps(entries[uid],ensure_ascii=False).encode()).hexdigest():
            issues.append('内容与已核对的场景不一致')
    if issues:
        labels=[];prompts=[];status='待核对'
    i.update(labels=labels,prompts=prompts,quality=status,issues=issues)
    if uid=='scrapling-official':
        version=re.search(r'(?m)^version:\s*["\x27]?([\d.]+)',docs.get('SKILL.md',''))
        if version:i['version']=version[1]
    if uid in ('shell','rename-chat'):i['ref']='/'+uid
    return i

def audit(items):
    return dict(count=len(items),templates=sum(len(x['prompts']) for x in items),status=dict(Counter(x['quality'] for x in items)),pending=[x['id'] for x in items if x['issues']])

