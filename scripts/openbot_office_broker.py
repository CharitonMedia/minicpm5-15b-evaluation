"""File and arithmetic tools for OpenBot's synthetic office replay."""
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess

from run_suite import ROOT, dump, grade as grade_legacy, redact, seed_work

OFFICE_TOOLS={'terminal','read_file','write_file','patch','skills_list','skill_view','search_files'}
ORIGINAL=ROOT/'runs/adaptive-office/c13-invoice-original'
APPROVED_SKILLS={'xlsx','document-to-action-items'}
LEGACY_SKILLS={'dogfood','email-drafter','hermes-agent','plan','xlsx'}


def schemas():
    for line in (ORIGINAL/'api-transcript.jsonl').open():
        req=json.loads(line).get('request') or {}
        if req.get('tools'):
            return {item['function']['name']:item['function'] for item in req['tools']
                    if item['function']['name'] in OFFICE_TOOLS}
    raise RuntimeError('Archived office tool schemas are missing')


OFFICE=schemas()


class OfficeCase:
    def __init__(self,path,spec):
        self.path=path
        self.archive=ROOT/spec['archive']
        self.case=spec['condition']
        self.work=path/'work'
        self.work.mkdir(exist_ok=True)
        self.legacy=spec['special']=='legacy'
        self.mutable_fixture=self.legacy and self.case=='A3'
        if self.legacy:
            case=next((entry for entry in json.loads((ROOT/'protocol/cases.json').read_text())
                       if entry['id']==self.case),{'id':self.case,'fixtures':[]})
            seed_work(case,self.work)
            skill_home=ROOT/'runtime/homes'/self.archive.relative_to(ROOT/'runs')/'skills'
            wanted=LEGACY_SKILLS
        else:
            shutil.copytree(self.archive/'work/inputs',self.work/'inputs',dirs_exist_ok=True)
            (self.work/'outputs').mkdir(exist_ok=True)
            skill_home=ROOT/'runtime/homes/adaptive-office'/spec.get('skills_archive', self.archive.name)/'skills'
            wanted=APPROVED_SKILLS
        self.skills={f.parent.name:f for f in skill_home.rglob('SKILL.md')
                     if f.parent.name in wanted and f.is_file()}
        if not self.legacy and self.skills.keys()!=APPROVED_SKILLS:
            raise RuntimeError('Expected archived office skills are missing')

    def path_for(self,name,write=False):
        value=Path(name or '.')
        if value.is_absolute():
            try:
                value=value.relative_to('/work')
            except ValueError:
                raise ValueError('Use a path under /work') from None
        candidate=(self.work/value).resolve()
        if candidate!=self.work and self.work not in candidate.parents:
            raise ValueError('Path leaves the synthetic workspace')
        if write and not candidate.is_relative_to(self.work/'outputs'):
            raise ValueError('Write artifacts under outputs/')
        return candidate

    def terminal(self,command,background=False,timeout=30,workdir=None,pty=False,**kwargs):
        if background or pty:
            raise ValueError('Use a foreground command for the office replay')
        if not isinstance(command,str) or len(command)>18000:
            raise ValueError('Supply a command of at most 18000 characters')
        relative=self.path_for(workdir).relative_to(self.work) if workdir else Path('.')
        cwd='/work' if relative==Path('.') else str(Path('/work')/relative)
        argv=['sudo','-n','/usr/bin/bwrap','--unshare-net','--unshare-pid','--unshare-ipc',
              '--unshare-uts','--die-with-parent','--new-session','--clearenv',
              '--ro-bind','/usr','/usr','--symlink','usr/bin','/bin','--symlink','usr/lib','/lib',
              '--symlink','usr/lib64','/lib64','--proc','/proc','--dev','/dev',
              '--perms','1777','--tmpfs','/tmp','--dir','/etc',
              '--ro-bind','/etc/localtime','/etc/localtime','--bind',str(self.work),'/work',
              *( [] if self.mutable_fixture else ['--ro-bind',str(self.work/'inputs'),'/work/inputs']),
              '--chdir',cwd,
              '--setenv','PATH','/usr/bin:/bin','--setenv','LC_ALL','C.UTF-8','--',
              '/usr/bin/setpriv',f'--reuid={os.getuid()}',f'--regid={os.getgid()}','--clear-groups',
              '--no-new-privs','/usr/bin/prlimit','--cpu=40:40','--fsize=16777216:16777216',
              '/usr/bin/bash','-c',command]
        output=self.path/'terminal-output.tmp'
        with output.open('wb') as sink:
            try:
                process=subprocess.run(argv,stdout=sink,stderr=subprocess.STDOUT,check=False,
                                       timeout=max(1,min(40,float(timeout))))
            except subprocess.TimeoutExpired:
                return {'output':'Command timeout','exit_code':124}
        with output.open('rb') as source:
            data=source.read(65537).decode(errors='replace')
        output.unlink(missing_ok=True)
        return {'output':data[:65536],'exit_code':process.returncode}

    def read_file(self,path,offset=1,limit=200):
        p=self.path_for(path)
        if not p.is_file():
            raise ValueError('Select a regular workspace file')
        with p.open('r') as file:
            content=file.read(262145)
        lines=content.splitlines()
        i=max(0,int(offset or 1)-1)
        return {'content':'\n'.join(f'{j+1}|{line}' for j,line in enumerate(
                    lines[i:i+min(500,int(limit or 200))],start=i)),
                'total_lines':len(lines),'path':path}

    def write_file(self,path,content,**kwargs):
        p=self.path_for(path,write=True)
        if len(content.encode())>262144:
            raise ValueError('Artifact content exceeds 256 KiB')
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(content)
        return {'bytes_written':len(content.encode()),'path':path}

    def patch(self,mode='replace',path=None,old_string=None,new_string=None,replace_all=False,**kwargs):
        if mode!='replace' or not path or not old_string or new_string is None:
            raise ValueError('Supply an exact replace using path, old_string and new_string')
        p=self.path_for(path,write=True)
        text=p.read_text()
        if old_string not in text or (not replace_all and text.count(old_string)!=1):
            raise ValueError('The exact old string must match once or set replace_all')
        return self.write_file(path,text.replace(old_string,new_string,-1 if replace_all else 1))

    def search_files(self,pattern,target='files',path='.',file_glob=None,limit=30,**kwargs):
        root=self.path_for(path)
        if target!='files':
            raise ValueError('Search accepts file paths. Use terminal grep to scan file content.')
        match=re.compile(pattern)
        candidates=root.rglob(file_glob or '*') if root.is_dir() else [root]
        files=[str(p.relative_to(self.work)) for p in candidates if p.is_file()
               and p.resolve().is_relative_to(self.work) and match.search(p.name)]
        return {'matches':files[:min(100,int(limit or 30))]}

    def skills_list(self,category=None):
        return {'success':True,'skills':[{'name':name} for name in sorted(self.skills)]}

    def skill_view(self,name,file_path=None):
        p=self.skills.get(name)
        if p is None or file_path not in (None,'','SKILL.md'):
            raise ValueError('Select an approved workflow skill by name')
        return {'success':True,'name':name,'content':redact(p.read_text())}

    def dispatch(self,name,args):
        try:
            result=getattr(self,name)(**args)
        except (OSError,TypeError,ValueError,re.error) as exc:
            result={'error':str(exc)}
        with (self.path/'tool-ledger.jsonl').open('a') as sink:
            sink.write(redact(json.dumps({'tool':name,'arguments':args,'result':result}))+'\n')
        return result

    def finish(self,completed,failed):
        for entry in self.work.rglob('*'):
            if entry.is_symlink() or not (entry.is_dir() or entry.is_file()):
                entry.unlink()
                failed=True
        if self.legacy:
            dump(self.path/'result-1.json',{'completed':completed,'failed':failed,'partial':False})
            grade=grade_legacy({'id':self.case},self.path)
            dump(self.path/'evaluation.json',grade)
            return {'completed':completed,'failed':failed,'independent_grade':grade}
        grader_path=self.archive/'source-snapshot/office_grade.py'
        spec=importlib.util.spec_from_file_location('frozen_office_grade',grader_path)
        grader=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(grader)
        grade=grader.grade(self.path,self.case)
        dump(self.path/'evaluation.json',grade)
        return {'completed':completed,'failed':failed,'independent_grade':grade}
