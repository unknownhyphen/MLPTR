"""Cold launch the clean MLPTR qBittorrent package; no seed or torrent supplied."""
import argparse,hashlib,re,stat,subprocess,sys,time
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"scripts"))
from achfs3 import Volume
from desktop_session import desktop_session

SEED="home/user/qbit-profile/qBittorrent/downloads/daybreak-local.txt"
SEED_SHA="56b5defb75ac618b11d637a4bb11515ed351c087b7e05af3ec26457db5c84af0"
QBIT_SHA="649ce51c0ea899f6166ae042063df7d8c653b7675a9f4518ffe889cf665d0ae2"
XACH_SHA="e7d42dc226a2e86d4c65a7c00d49c32465b6682c187e1377c8c0040db50b1342"


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("iso","disk","out"):p.add_argument(name,type=Path)
    p.add_argument("--notice-reference",type=Path,help="prior actual 1024x768 guest notice screenshot (optional)")
    p.add_argument("--ata",action="store_true",help="use the matching ATA desktop-storage ISO instead of NVMe")
    a=p.parse_args();disk=a.disk.resolve(strict=True);iso=a.iso.resolve(strict=True);out=a.out.resolve()
    if disk.suffix!=".img" or not stat.S_ISREG(disk.stat().st_mode) or not stat.S_ISREG(iso.stat().st_mode):raise ValueError("only ordinary scratch image and ISO files")
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):raise ValueError("empty evidence output required")
    with Volume(disk) as v:
        for path,expected in (("usr/bin/qbittorrent",QBIT_SHA),("bin/xach-bounded",XACH_SHA)):
            assert v.digest(path).hex()==expected,path
    print("Fresh MLPTR runtime stock executable verified",flush=True)
    template=None
    if a.notice_reference:
        with Image.open(a.notice_reference) as im:template=im.convert("RGB").crop((661,373,741,397))
    drive=("-drive","file="+str(disk)+",format=raw,if=ide,index=0,cache=writeback") if a.ata else (
        "-drive","file="+str(disk)+",format=raw,if=none,id=scratch,cache=writeback","-device","nvme,id=nvme0,serial=ACHERNAR-SCRATCH","-device","nvme-ns,drive=scratch,bus=nvme0,nsid=1")
    log=out/"serial.log"
    vm=subprocess.Popen(["qemu-system-x86_64","-accel","tcg","-cpu","max","-m","768","-vga","std","-display","none","-serial","file:"+str(log),"-no-reboot","-boot","d","-cdrom",str(iso),"-qmp","stdio","-netdev","user,id=lan,restrict=on","-device","e1000,netdev=lan,mac=52:54:00:12:34:56","-object","rng-random,id=achrng,filename=/dev/urandom","-device","virtio-rng-pci,rng=achrng,disable-modern=on",*drive],stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=0)
    complete=False
    try:
        q,mon,serial,until,move,click,key,cap=desktop_session(vm,log,out)
        def ocr(im):
            scratch=out/".ocr.png";im.save(scratch)
            return subprocess.check_output(["tesseract",str(scratch),"stdout"],stderr=subprocess.DEVNULL,text=True).lower()
        def ack(im):
            if template:
                scan=im.convert("RGB");anchor=template.crop((0,11,template.width,12)).tobytes()
                for y in range(250,560):
                    pos=scan.crop((0,y,scan.width,y+1)).tobytes().find(anchor)
                    if pos>=0 and pos%3==0:
                        x=pos//3;top=y-11
                        if scan.crop((x,top,x+template.width,top+template.height)).tobytes()==template.tobytes():click(x+template.width//2,top+template.height//2);return
            key("ret") # visible legal notice's default focused OK, not a synthetic pass
        click(40,20)
        for ch in "terminal":key(ch)
        key("ret");until(lambda:"[terminal] first frame acknowledged" in serial(),"terminal")
        click(315,103);time.sleep(.4)
        names={" ":"spc","/":"slash","-":"minus",".":"dot",":":"shift-semicolon"}
        for ch in "runwindow /bin/xach-bounded :0 /bin/dash /qbit-launch":key(names.get(ch,ch))
        key("ret")
        start=len(serial())
        for i in range(44):
            time.sleep(5);im=cap("qbit-%02d"%i);words=ocr(im)
            if "no further notices will be issued" in words or "legal notice" in words:cap("legal");ack(im);time.sleep(1)
            if all(w in words for w in ("seeding","trackers","content","progress")):
                cap("main");complete=True
                key("ctrl-q");time.sleep(3);cap("closed");break
            if "collected pid=" in serial()[start:]:break
        q("quit");assert vm.wait(timeout=15)==0
    finally:
        if vm.poll() is None:vm.terminate();vm.wait(timeout=15)
        with Volume(disk) as v:assert v.digest("usr/bin/qbittorrent").hex()==QBIT_SHA
    assert complete,"Actual qBittorrent main window not established"
    print("Genuine qBittorrent clean package main window PASS; no torrent supplied")

if __name__=="__main__":main()
