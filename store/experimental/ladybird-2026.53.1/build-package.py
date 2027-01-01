#!/usr/bin/env python3
"""Experimental upstream Ladybird APKG; verified signed Debian closure; no app execution or maintainer hooks."""
from pathlib import Path
import argparse,collections,hashlib,json,os,shutil,subprocess,sys

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('achernar',type=Path);p.add_argument('work',type=Path);p.add_argument('launcher',type=Path);a=p.parse_args();root=a.work.resolve();sys.path.insert(0,str(a.achernar.resolve()/'scripts'))
 import achpkg
 from konsole_debian_runtime import Runtime,signed_rows,LIBDIRS,LOADER
 def sha(p):
  with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
 deb=root/'ladybird.deb'
 if deb.is_symlink() or deb.stat().st_size!=85645944 or sha(deb)!='bc8db16241855e0945b65c755195d4f3b93589d4dd840986a3f1b6c79a223402':raise ValueError('original official .deb digest/size mismatch')
 # dpkg-deb -x only extracts this exact independently pinned official object; never runs hooks.
 upstream=root/'upstream'; upstream.mkdir(exist_ok=False)
 subprocess.run(['dpkg-deb','-x',str(deb),str(upstream)],check=True)
 payload=root/'payload';payload.mkdir(exist_ok=False)
 for p in sorted(upstream.rglob('*')):
  if p.is_dir():continue
  rel=p.relative_to(upstream).as_posix()
  if rel=='usr/bin/ladybird':continue # launcher exports this command via APKG
  achpkg.path(rel); real=p.resolve(strict=True)
  if not real.is_relative_to(upstream.resolve()) or not real.is_file():raise ValueError('upstream alias escapes payload')
  dest=payload/rel;dest.parent.mkdir(parents=True,exist_ok=True);os.link(real,dest)
 repo,rows=signed_rows(root/'debian-cache',root/'plan.json',())
 rt=Runtime(root/'debs',rows,payload);rt.update()
 bundled=payload/'opt/ladybird/lib';pending=collections.deque();seen=set()
 for path in sorted((payload/'opt/ladybird').rglob('*')):
  if path.is_file():
   with path.open('rb') as f:magic=f.read(4)
   if magic==b'\x7fELF':pending.append(path)
 pending.append(rt.copy(rt.unique(LOADER),LOADER));rt.copy(rt.unique(LOADER),'lib64/ld-linux-x86-64.so.2')
 while pending:
  path=pending.popleft();rel=path.relative_to(payload).as_posix()
  if rel in seen:continue
  seen.add(rel)
  for need in rt.deps(path):
   x=bundled/need
   if x.is_file():pending.append(x);continue
   candidates=[rt.unique(folder+'/'+need) for folder in LIBDIRS]
   sel=next((m for m in candidates if m and rt.follow(m)),None)
   if not sel:raise ValueError(f'{rel}: unresolved {need}')
   pending.append(rt.copy(sel,sel.path))
 # Include bounded locale/font/keyboard data, actual source notices for included Debian libraries.
 for path in sorted(rt.index):
  if path.startswith(('usr/lib/locale/C.utf8/','usr/share/fonts/truetype/dejavu/','usr/share/X11/xkb/')):
   m=rt.unique(path)
   if m and rt.follow(m):rt.copy(m,path)
 used={v['package'] for v in rt.origin.values()}
 for name in sorted(used):
  if rt.copy_copyright(name) is None:raise ValueError('missing Debian notice: '+name)
 (payload/'etc').mkdir(exist_ok=True)
 (payload/'etc/ladybird-fonts.conf').write_text('<?xml version="1.0"?>\n<!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd">\n<fontconfig><dir prefix="relative">../usr/share/fonts/truetype/dejavu</dir><cachedir prefix="xdg">fontconfig</cachedir></fontconfig>\n')
 entry=payload/'bin/ladybird';entry.parent.mkdir(exist_ok=True)
 subprocess.run(['cc','-Os','-Wall','-Wextra','-Werror','-fno-stack-protector','-fno-asynchronous-unwind-tables','-fno-pie','-no-pie','-nostdlib','-static','-Wl,--build-id=none,-z,noexecstack','-s',str(a.launcher.resolve()),'-o',str(entry)],check=True)
 prov=payload/'provenance';prov.mkdir();shutil.copyfile(a.launcher,prov/'launcher.c')
 stock=payload/'opt/ladybird/bin/ladybird'; info={'source':'https://apt.ladybird.org/pool/main/l/ladybird/ladybird_2026.53.1-1~ubuntu24.04_amd64.deb','sha256':sha(deb),'stock_executable_sha256':sha(stock),'debian_generation':hashlib.sha256(repo.inrelease).hexdigest(),'debian_packages':{n:rows[n] for n in sorted(used)},'debian_runtime_files':rt.origin,'qualification':'experimental candidate, no GUI acceptance implied'}
 (prov/'runtime.json').write_text(json.dumps(info,sort_keys=True,separators=(',',':'))+'\n');out=root/'ladybird.apkg';print('sources:',len(seen),'Debian runtime packages:',len(used),flush=True)
 digest=achpkg.pack(payload,out,'ladybird','2026.53.1','bin/ladybird',commands=[{'name':'ladybird','path':'bin/ladybird','profile':'linux-xach'}]);print('APKG',out.stat().st_size,digest,flush=True)
if __name__=='__main__':main()
