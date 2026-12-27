from pathlib import Path
import time,os,hashlib
from importlib.metadata import distributions
import json

def library():
    return Path(os.environ.get('LOCALAPPDATA',Path.home()))/'HuggingFace'/'transformers'/'Lib'/'site-packages'

def transformers_version():
    for d in distributions(path=[str(library())],name='transformers'):
        return d.version
    return ''

def stamp(data):
    home=Path(os.environ.get('CODEX_HOME',Path.home()/'.codex'))
    paths={home/'config.toml',home/'plugins/cache',library(),Path('guide.txt'),Path('scenes.txt'),Path('approved.json')}
    for base in (home/'skills',Path.home()/'.agents/skills',home/'skills/.system'):
        paths.add(base)
        if base.is_dir():
            for sub in base.iterdir():
                if sub.is_dir(): paths.update([sub,sub/'SKILL.md'])
    for item in data.get('items',[]):
        if item.get('path'):
            root=Path(item['path']).parent
            paths.update(root/x for x in ['SKILL.md','README.md','docs','references','examples',*item.get('documents',[])])
    for v in data.get('plugins',[]):
        if v.get('path'):
            base=Path(v['path'])
            paths.update((base,base.parent,base/'.codex-plugin/plugin.json',base/'skills'))
    h=hashlib.sha256()
    for p in sorted(paths):
        try:
            st=p.stat()
            h.update(str((str(p),st.st_mtime_ns,st.st_size)).encode())
        except OSError:
            continue
    return h.hexdigest()

def revision(data):
    return hashlib.sha256(json.dumps([data[k] for k in ('items','plugins','flows','errors')],sort_keys=True).encode()).hexdigest()
