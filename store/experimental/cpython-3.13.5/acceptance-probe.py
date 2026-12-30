import sys,json,math,hashlib,ctypes,sqlite3,zlib,ssl,zoneinfo,pathlib
assert sys.version_info[:3]==(3,13,5)
print("Python",sys.version.split()[0],flush=True)
assert zlib.decompress(zlib.compress(b"Achernar"))==b"Achernar"
assert math.isqrt(81)==9
print("Compression and math passed",flush=True)
C=ctypes.CFUNCTYPE(ctypes.c_int,ctypes.c_int)
fns=[C(lambda v,i=i:v+i) for i in range(25)]
assert [f(100) for f in fns]==list(range(100,125))
maps=open('/proc/self/maps').read().splitlines(); assert not any('w' in l.split()[1] and 'x' in l.split()[1] for l in maps)
print("25 callbacks, no writable executable mappings",flush=True)
p=pathlib.Path("/home/user/Documents/mlptr-python.json"); p.write_text(json.dumps({"sum":sum(range(101)),"python":sys.version.split()[0]}))
db=sqlite3.connect(":memory:");db.execute("create table test (v integer)");db.execute("insert into test values (42)");assert db.execute("select v from test").fetchone()==(42,)
print("SQLite, SHA256, JSON:",hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
print("SSL runtime:",ssl.OPENSSL_VERSION,flush=True)
print("Time zone:",zoneinfo.ZoneInfo("America/Manaus"),flush=True)
print("MLPTR PYTHON PACKAGE PASS",flush=True)
