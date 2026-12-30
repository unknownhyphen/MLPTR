#!/usr/bin/env python3
"""Reassemble the signed private MLPTR CPython bundle from Git chunks."""
import argparse,hashlib,json,os,re,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def dig(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(ok,message):
    if not ok:raise ValueError(message)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path);p.add_argument('--trusted-key-sha256',required=True)
    a=p.parse_args();out=a.output.resolve()
    need(not out.exists() and not a.output.is_symlink(),'refusing existing output')
    release=HERE/'release.json'
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        tmp=Path(td);key=tmp/'key.der';sig=tmp/'release.sig'
        key.write_bytes(bytes.fromhex((HERE/'release-key.der.hex').read_text()))
        sig.write_bytes(bytes.fromhex((HERE/'release.sig.hex').read_text()))
        need(re.fullmatch(r'[0-9a-f]{64}',a.trusted_key_sha256) and dig(key)==a.trusted_key_sha256,'untrusted development key')
        subprocess.run(['openssl','pkeyutl','-verify','-rawin','-pubin','-keyform','DER','-inkey',str(key),'-sigfile',str(sig),'-in',str(release)],check=True)
        r=json.loads(release.read_text());need(r['schema']=='mlptr-large-linux-bundle-v1' and r['name']=='python','wrong release')
        need(dig(HERE/'package.py')==r['packageRecipeSha256'] and dig(HERE/'package-lock.json')==r['packageLockSha256'],'recipe or lock mismatch')
        bundle=tmp/'bundle'
        with bundle.open('xb') as dest:
            for i,c in enumerate(r['chunks']):
                n=f'part-{i:03d}'
                need(c['file']==n,'chunk order/name mismatch')
                f=HERE/'chunks'/n
                need(f.is_file() and not f.is_symlink() and f.stat().st_size==c['size'] and dig(f)==c['sha256'],'chunk mismatch '+n)
                with f.open('rb') as source:
                    while b:=source.read(65536):dest.write(b)
        need(bundle.stat().st_size==r['artifact']['size'] and dig(bundle)==r['artifact']['sha256'],'bundle mismatch')
        os.link(bundle,out)
    print('Verified and reassembled',out)
if __name__=='__main__':main()
