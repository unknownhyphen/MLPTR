#!/usr/bin/env python3
"""Fetch the exact upstream release and signed Debian plan, with no host install."""
import argparse, concurrent.futures, hashlib, json, shutil, subprocess, sys
from pathlib import Path

def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('achernar',type=Path);p.add_argument('work',type=Path);a=p.parse_args();root=a.work.resolve();root.mkdir(parents=True,exist_ok=True)
 sys.path.insert(0,str(a.achernar.resolve()/'scripts'));import mlptr_debian_index as idx
 plan=json.loads(Path(__file__).with_name('package-lock.json').read_text());cache=root/'debian-cache'
 if not (cache/'CURRENT').is_file():idx.refresh(cache)
 repo=idx.Repository(cache)
 if hashlib.sha256(repo.inrelease).hexdigest()!=plan['source_generation']:raise ValueError('signed generation differs from reviewed lock; supply matching authenticated cache')
 records={idx._record_id(r):r for r in repo.load_packages({r['Package'] for r in plan['packages']})}
 for r in plan['packages']:
  if idx._payload(records[idx._record_id(r)])!=idx._payload(r):raise ValueError('package lock does not match authenticated record')
 deb=root/'ladybird.deb'
 if not deb.exists():
  tmp=root/'ladybird.deb.pending'
  if tmp.exists():raise FileExistsError(tmp)
  subprocess.run(['curl','--fail','--location','--max-time','180','--output',str(tmp),'https://apt.ladybird.org/pool/main/l/ladybird/ladybird_2026.53.1-1~ubuntu24.04_amd64.deb'],check=True)
  if tmp.stat().st_size!=85645944 or sha(tmp)!='bc8db16241855e0945b65c755195d4f3b93589d4dd840986a3f1b6c79a223402':raise ValueError('upstream download mismatch')
  tmp.rename(deb)
 if deb.is_symlink() or deb.stat().st_size!=85645944 or sha(deb)!='bc8db16241855e0945b65c755195d4f3b93589d4dd840986a3f1b6c79a223402':raise ValueError('upstream digest mismatch')
 dest=root/'debs';dest.mkdir(exist_ok=True)
 def fetch(r):
  exact=records[idx._record_id(r)];out=dest/(r['Package']+'.deb')
  if not out.exists():repo.fetch_verified_package(exact,out)
  if out.is_symlink() or out.stat().st_size!=int(r['Size']) or sha(out)!=r['SHA256']:raise ValueError('cached archive mismatch: '+r['Package'])
 with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(fetch,plan['packages']))
 (root/'plan.json').write_text(json.dumps(plan,sort_keys=True,indent=2)+'\n');print('Verified upstream Ladybird and',len(plan['packages']),'Debian archives')
if __name__=='__main__':main()
