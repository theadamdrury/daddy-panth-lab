import re,gzip,base64,json,hashlib
from repo import BASE as ORIG
def read_shell():
    h=open(ORIG,encoding='utf-8').read()
    m=re.search(r'const BLOBS=(\{.*?\});',h,re.S)
    blobs=json.loads(m.group(1))
    books={k:gzip.decompress(base64.b64decode(v)).decode('utf-8') for k,v in blobs.items()}
    return h,m,books
def pack(s):
    return base64.b64encode(gzip.compress(s.encode('utf-8'),9,mtime=0)).decode()
LOG=[]
def rep(s,old,new,count=1,tag=''):
    n=s.count(old)
    if count is not None and n!=count:
        raise AssertionError(f'[{tag}] expected {count} of {old[:90]!r}, found {n}')
    if n==0: raise AssertionError(f'[{tag}] missing {old[:90]!r}')
    LOG.append((tag,old[:70],n))
    return s.replace(old,new)
def rrep(s,pat,new,count=1,tag='',flags=0):
    r,n=re.subn(pat,new,s,flags=flags)
    if count is not None and n!=count: raise AssertionError(f'[{tag}] regex {pat[:80]!r} matched {n}, expected {count}')
    LOG.append((tag,pat[:70],n)); return r
