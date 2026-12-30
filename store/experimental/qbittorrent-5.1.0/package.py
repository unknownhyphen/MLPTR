#!/usr/bin/env python3
"""Build/stage the pinned MLPTR qBittorrent Linux bundle (offline, fresh images only)."""
import argparse, hashlib, io, json, re, subprocess, sys, tarfile, tempfile
from pathlib import Path

ORIGINAL='629c50f09a735625c21936c66ca31d55aacf94b1cbb47d625721d991902cd759'
QBIT='649ce51c0ea899f6166ae042063df7d8c653b7675a9f4518ffe889cf665d0ae2'
XACH='e7d42dc226a2e86d4c65a7c00d49c32465b6682c187e1377c8c0040db50b1342'
LAUNCHER=b'''export HOME=/home/user TMPDIR=/tmp LANG=C.UTF-8 LC_ALL=C.UTF-8 XDG_RUNTIME_DIR=/tmp
export LD_LIBRARY_PATH=/usr/lib/x86_64-linux-gnu
export QT_QPA_PLATFORM=xcb QT_PLUGIN_PATH=/usr/lib/x86_64-linux-gnu/qt6/plugins
export LD_PRELOAD=/qt6-plugin-map.so
exec /usr/bin/qbittorrent --profile=/home/user/qbit-profile --no-splash
'''
# Stock qBittorrent supports this setting; normal hash checks remain enabled.
CONFIG=b'[BitTorrent]\nSession\\DiskIOType=Posix\n'
EXTRA={'launcher/qbittorrent.sh':LAUNCHER,'config/qBittorrent.conf':CONFIG}
SHA=lambda b:hashlib.sha256(b).hexdigest()
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(ok,message):
    if not ok: raise ValueError(message)
def safe(name):return bool(name) and '\\' not in name and not name.startswith('/') and all(x not in ('','.','..') for x in name.split('/'))
def files(path):
    z=subprocess.Popen(['zstd','-dc','--',str(path)],stdout=subprocess.PIPE)
    seen=set()
    try:
        with tarfile.open(fileobj=z.stdout,mode='r|') as t:
            for m in t:
                require(m.isfile() and safe(m.name) and m.name not in seen and m.size<=80*1024**2,'invalid archive entry')
                seen.add(m.name)
                with t.extractfile(m) as f: yield m,f
        require(z.wait()==0,'zstd failed')
    finally:
        if z.poll() is None:z.kill();z.wait()
def record(f): return hashlib.file_digest(f,'sha256').hexdigest()
def validate_manifest(m,actual):
    expected={'payload/'+x['path']:(x['bytes'],x['sha256']) for x in m['files']}
    require(len(expected)==len(m['files'])==720 and actual==expected,'payload manifest mismatch')
    require(sum(n for n,h in actual.values())==138965432,'unexpected payload size')
    require(expected['payload/usr/bin/qbittorrent'][1]==QBIT and expected['payload/bin/xach-bounded'][1]==XACH,'unexpected program binaries')
    return expected

def build(source,out):
    require(digest(source)==ORIGINAL,'wrong pinned original Daybreak fixture')
    require(not out.exists(),'output already exists')
    actual={}; manifest=None
    for m,f in files(source):
        if m.name.startswith('payload/'):actual[m.name]=(m.size,record(f))
        elif m.name=='manifest.json':manifest=json.load(f)
    require(manifest is not None,'missing manifest');validate_manifest(manifest,actual)
    manifest['kind']='mlptr-experimental-linux-runtime-v1';manifest.pop('owned_fixture',None);manifest.pop('special_files',None)
    manifest['package_extras']={k:SHA(v) for k,v in EXTRA.items()}
    manifest['qualified']='Prior Daybreak stock GUI and private BitTorrent transfer; public transfer and native Store unsupported.'
    mf=json.dumps(manifest,sort_keys=True,separators=(',',':')).encode()+b'\n'
    def add(t,name,data):
        ti=tarfile.TarInfo(name);ti.size=len(data);ti.mode=0o644;t.addfile(ti,io.BytesIO(data))
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        tmp=Path(td)/'bundle.tar.zst'
        with tmp.open('wb') as stream:
            z=subprocess.Popen(['zstd','-q','-T1','-12','-c'],stdin=subprocess.PIPE,stdout=stream)
            try:
                with tarfile.open(fileobj=z.stdin,mode='w|',format=tarfile.GNU_FORMAT) as t:
                    for m,f in files(source):
                        if m.name.startswith(('payload/','licenses/','source/','provenance/')):
                            ti=tarfile.TarInfo(m.name);ti.size=m.size;ti.mode=0o644;t.addfile(ti,f)
                    for name,data in EXTRA.items():add(t,name,data)
                    add(t,'manifest.json',mf)
                z.stdin.close();require(z.wait()==0,'compression failed')
            finally:
                if z.poll() is None:z.kill();z.wait()
        verify(tmp,digest(tmp));tmp.rename(out)
    print(out, out.stat().st_size, digest(out))

def verify(archive,expected_sha):
    require(re.fullmatch(r'[0-9a-f]{64}',expected_sha) and digest(archive)==expected_sha,'archive SHA-256 mismatch')
    actual={};extras={};manifest=None
    for m,f in files(archive):
        if m.name.startswith('payload/'):actual[m.name]=(m.size,record(f))
        elif m.name in EXTRA:extras[m.name]=record(f)
        elif m.name=='manifest.json':manifest=json.load(f)
        else:require(m.name.startswith(('licenses/','source/','provenance/')),'unexpected non-runtime content')
    require(manifest and manifest['kind']=='mlptr-experimental-linux-runtime-v1','unknown bundle')
    expected=validate_manifest(manifest,actual)
    require(extras==manifest['package_extras']=={k:SHA(v) for k,v in EXTRA.items()},'launcher/config mismatch')
    return expected

def stage(archive,expected_sha,disk,achernar):
    # This adapter does not modify an existing OS volume or physical device.
    require(disk.suffix=='.img' and not disk.exists() and not disk.is_symlink(),'new scratch .img required')
    expected=verify(archive,expected_sha)
    sys.path.insert(0,str(achernar.resolve(strict=True)/'scripts'))
    from achfs3 import Volume,create
    from provision_fonts import provision
    with tempfile.TemporaryDirectory(dir=disk.parent) as td:
        image=Path(td)/'stage.img'; scratch=Path(td)/'file'
        create(image,256*1024**2);provision(image)
        with Volume(image,True) as v:
            for d in ('tmp','home/user/qbit-profile/qBittorrent/config','home/user/qbit-profile/qBittorrent/downloads','home/user/Downloads','home/user/Documents'):
                v.mkdir(d)
            destinations={'launcher/qbittorrent.sh':'qbit-launch','config/qBittorrent.conf':'home/user/qbit-profile/qBittorrent/config/qBittorrent.conf'}
            for m,f in files(archive):
                if m.name in expected:target=m.name.removeprefix('payload/'); h=expected[m.name][1]
                elif m.name in destinations:target=destinations[m.name];h=SHA(EXTRA[m.name])
                else:continue
                with scratch.open('wb') as o:
                    while (b:=f.read(65536)):o.write(b)
                require(digest(scratch)==h,'copy digest mismatch');v.install(scratch,target)
                require(v.digest(target).hex()==h,'guest file digest mismatch');scratch.unlink()
        with Volume(image) as v:
            for m,(n,h) in expected.items():require(v.digest(m.removeprefix('payload/')).hex()==h,'remount verification failed')
            for m,target in destinations.items():require(v.digest(target).hex()==SHA(EXTRA[m]),'remount config mismatch')
        # Hard link is exclusive and atomic; no existing disk is overwritten.
        import os
        os.link(image,disk)
    print(f'Staged {len(expected)} exact payload files and POSIX config on {disk}; remount verified')

def main():
    p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='cmd',required=True)
    a=s.add_parser('build');a.add_argument('source',type=Path);a.add_argument('output',type=Path)
    a=s.add_parser('verify');a.add_argument('archive',type=Path);a.add_argument('sha256')
    a=s.add_parser('stage');a.add_argument('archive',type=Path);a.add_argument('sha256');a.add_argument('disk',type=Path);a.add_argument('--achernar',type=Path,required=True)
    x=p.parse_args();
    if x.cmd=='build':build(x.source,x.output)
    elif x.cmd=='verify':print('Verified',len(verify(x.archive,x.sha256)),'payload files')
    else:stage(x.archive,x.sha256,x.disk,x.achernar)
if __name__=='__main__':main()
