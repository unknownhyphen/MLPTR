#!/usr/bin/env python3
"""MLPTR CPython large offline Linux bundle. Only stage fresh scratch images."""
import argparse, hashlib, io, json, os, re, subprocess, sys, tarfile, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
MAX_FILES=3500
MAX_TOTAL=128*1024*1024
SHA=lambda data:hashlib.sha256(data).hexdigest()
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,msg):
    if not ok:raise ValueError(msg)
def safe(n):
    return bool(n) and len(n)<=240 and not n.startswith('/') and '\\' not in n and all(x not in ('','.','..') for x in n.split('/'))
def lock():return json.loads((HERE/'package-lock.json').read_text())
LAUNCH=b'''export PYTHONHOME=/usr PYTHONDONTWRITEBYTECODE=1 LC_ALL=C TERM=dumb
export LD_LIBRARY_PATH=/opt/mlptr/python/lib:/lib/x86_64-linux-gnu
cd /home/user
if [ "$#" -eq 0 ]; then
    exec /usr/bin/python3.13 -B -i
fi
exec /usr/bin/python3.13 -B "$@"
'''
def build(debs,ffi,ffi_source,patch,out):
    require(not out.exists(),'output exists')
    pins=lock()
    require(digest(ffi)==pins['ffiSha256'] and digest(ffi_source)==pins['ffiSourceSha256'],'libffi input mismatch')
    # The patch is verified by the pinned Achernar Git blob; the result binary
    # is independently pinned above and is the one exercised in the guest.
    require(digest(patch)=='8bb151ce95fec746da305aa33d54e09f98c10e3232038dafb8e930617f5abfdf','libffi patch mismatch')
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        root=Path(td)/'debian';root.mkdir()
        for p in pins['debian']:
            a=debs/p['archive']
            require(digest(a)==p['sha256'],'Debian archive hash mismatch '+p['name'])
            subprocess.run(['dpkg-deb','-x',str(a),str(root)],check=True)
        payload={}
        def put(name,p):
            p=p.resolve(strict=True)
            require(p.is_file() and safe(name) and name not in payload,'bad/duplicate payload '+name)
            payload[name]=p
        exe=root/'usr/bin/python3.13'
        require(digest(exe)==pins['pythonExeSha256'],'not the qualified stock Python')
        put('usr/bin/python3.13',exe);put('bin/dash',root/'usr/bin/dash')
        for p in (root/'usr/lib/python3.13').rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':put(str(p.relative_to(root)),p)
        lib=root/'usr/lib/x86_64-linux-gnu'
        put('lib64/ld-linux-x86-64.so.2',lib/'ld-linux-x86-64.so.2')
        todo=[exe,root/'usr/bin/dash']+[p for p in payload.values() if p.suffix=='.so']
        seen=set()
        while todo:
            p=todo.pop()
            dyn=subprocess.check_output(['readelf','-dW',str(p)],text=True)
            for n in re.findall(r'\(NEEDED\).*?\[(.*?)\]',dyn):
                require(re.fullmatch(r'[A-Za-z0-9_.+-]+',n) is not None,'bad DT_NEEDED')
                if n in seen:continue
                seen.add(n);put('lib/x86_64-linux-gnu/'+n,lib/n);todo.append(lib/n)
        put('opt/mlptr/python/lib/libffi.so.8',ffi)
        for name in ('etc/mime.types','etc/protocols','etc/services','etc/networks'):
            if (root/name).is_file():put(name,root/name)
        # Include the time zones tested/commonly needed on this system. Full
        # general timezone package remains the pinned Debian input.
        for z in ('UTC','Etc/UTC','America/Manaus','America/Sao_Paulo','Europe/Lisbon','America/New_York'):
            p=root/'usr/share/zoneinfo'/z
            if p.is_file():put('usr/share/zoneinfo/'+z,p)
        launch=Path(td)/'launcher';launch.write_bytes(LAUNCH);put('python-launch',launch)
        # Append Debian license notices and exact source provenance, not a
        # host installation or arbitrary per-package maintainer script.
        extra={}
        for p in pins['debian']:
            q=root/'usr/share/doc'/p['name']/'copyright'
            require(q.is_file(),'missing Debian notice '+p['name'])
            extra['licenses/debian/'+p['name']+'.copyright']=q.resolve()
        extra['source/libffi-3.4.8.tar.gz']=ffi_source
        extra['source/achernar-linux-static-tramp.patch']=patch
        extra['provenance/package-lock.json']=HERE/'package-lock.json'
        allfiles={'payload/'+n:p for n,p in payload.items()}|extra
        manifest={'kind':'mlptr-experimental-linux-runtime-v1','name':'python','version':'3.13.5-2+deb13u5','files':{n:{'bytes':p.stat().st_size,'sha256':digest(p)} for n,p in sorted(allfiles.items())}}
        require(len(allfiles)<MAX_FILES and sum(x['bytes'] for x in manifest['files'].values())<=MAX_TOTAL,'payload exceeds bounds')
        mf=(json.dumps(manifest,sort_keys=True,separators=(',',':'))+'\n').encode()
        with out.open('xb') as stream:
            z=subprocess.Popen(['zstd','-q','-T1','-12','-c'],stdin=subprocess.PIPE,stdout=stream)
            try:
                with tarfile.open(fileobj=z.stdin,mode='w|',format=tarfile.GNU_FORMAT) as t:
                    for n,p in sorted(allfiles.items()):
                        ti=tarfile.TarInfo(n);ti.mode=0o644;ti.size=p.stat().st_size
                        with p.open('rb') as f:t.addfile(ti,f)
                    ti=tarfile.TarInfo('manifest.json');ti.mode=0o644;ti.size=len(mf);t.addfile(ti,io.BytesIO(mf))
                z.stdin.close();require(z.wait()==0,'zstd compression failed')
            finally:
                if z.poll() is None:z.kill();z.wait()
    print(out.stat().st_size,digest(out),len(verify(out,digest(out))['files']))
def entries(archive):
    z=subprocess.Popen(['zstd','-dc','--',str(archive)],stdout=subprocess.PIPE)
    seen=set();total=0
    try:
        with tarfile.open(fileobj=z.stdout,mode='r|') as t:
            for m in t:
                require(m.isfile() and safe(m.name) and m.name not in seen and len(seen)<MAX_FILES and m.size<=16*1024**2,'invalid tar member')
                total+=m.size;require(total<=MAX_TOTAL,'bundle too large');seen.add(m.name)
                with t.extractfile(m) as f:yield m,f
        require(z.wait()==0,'zstd failed')
    finally:
        if z.poll() is None:z.kill();z.wait()
def verify(archive,sha):
    require(re.fullmatch(r'[0-9a-f]{64}',sha) is not None and digest(archive)==sha,'bundle hash mismatch')
    actual={};mf=None
    for m,f in entries(archive):
        if m.name=='manifest.json':
            require(m.size<=2*1024**2,'manifest too large');mf=json.load(f)
        else:
            require(m.name.startswith(('payload/','licenses/','source/','provenance/')),'unexpected member')
            actual[m.name]={'bytes':m.size,'sha256':hashlib.file_digest(f,'sha256').hexdigest()}
    require(mf and mf.get('kind')=='mlptr-experimental-linux-runtime-v1' and mf.get('name')=='python' and mf['files']==actual,'manifest mismatch')
    require(actual['payload/usr/bin/python3.13']['sha256']==lock()['pythonExeSha256'],'wrong interpreter')
    require(actual['payload/opt/mlptr/python/lib/libffi.so.8']['sha256']==lock()['ffiSha256'],'wrong ffi')
    require(actual['payload/python-launch']['sha256']==SHA(LAUNCH),'launcher mismatch')
    return mf
def stage(archive,sha,disk,achernar):
    require(disk.suffix=='.img' and not disk.exists() and not disk.is_symlink(),'fresh .img only')
    mf=verify(archive,sha)
    sys.path.insert(0,str(achernar.resolve(strict=True)/'scripts'))
    from achfs3 import Volume,create
    from provision_fonts import provision
    with tempfile.TemporaryDirectory(dir=disk.parent) as td:
        image=Path(td)/'stage.img';scratch=Path(td)/'input'
        create(image,128*1024**2);provision(image)
        with Volume(image,True) as v:
            for d in ('tmp','home/user/Documents'):v.mkdir(d)
            for m,f in entries(archive):
                if not m.name.startswith('payload/'):continue
                dest=m.name.removeprefix('payload/');expected=mf['files'][m.name]['sha256']
                with scratch.open('wb') as o:
                    while b:=f.read(65536):o.write(b)
                require(digest(scratch)==expected,'copy mismatch')
                v.install(scratch,dest);require(v.digest(dest).hex()==expected,'installed digest mismatch');scratch.unlink()
        with Volume(image) as v:
            for n,rec in mf['files'].items():
                if n.startswith('payload/'):require(v.digest(n.removeprefix('payload/')).hex()==rec['sha256'],'remount digest mismatch')
        os.link(image,disk)
    print('Fresh scratch image verified:',disk)
def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    b=sub.add_parser('build')
    for field in ('debs','ffi','ffi_source','patch','out'):b.add_argument(field,type=Path)
    v=sub.add_parser('verify');v.add_argument('archive',type=Path);v.add_argument('sha256')
    s=sub.add_parser('stage');s.add_argument('archive',type=Path);s.add_argument('sha256');s.add_argument('disk',type=Path);s.add_argument('--achernar',type=Path,required=True)
    a=p.parse_args()
    if a.cmd=='build':build(a.debs.resolve(),a.ffi.resolve(),a.ffi_source.resolve(),a.patch.resolve(),a.out.resolve())
    elif a.cmd=='verify': print('Verified',len(verify(a.archive,a.sha256)['files']),'members')
    else:stage(a.archive,a.sha256,a.disk,a.achernar)
if __name__=='__main__':main()
