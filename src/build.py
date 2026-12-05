import sys,os,json,hashlib,re
sys.path.insert(0,os.path.dirname(__file__));sys.path.insert(0,os.path.join(os.path.dirname(__file__),'v3'));sys.path.insert(0,os.path.join(os.path.dirname(__file__),'v32'))
from core import *
from repo import ROOT, DATA, SRC, OUT, BOOKS
import math_patches as MP
shell,m,books=read_shell()
os.makedirs(BOOKS,exist_ok=True)
books['panth']=MP.panth(books['panth']);books['ryze']=MP.ryze(books['ryze']);books['jayce']=MP.jayce(books['jayce'])
try:
    import data_patches as DP
    books=DP.apply(books)
except ImportError: print('no data patches yet')
import cleanup as CL
books=CL.apply(books)
books['panth']=rep(books['panth'],"typical'} Diamond top has ~","typical'} top laner on the lab's gold pace (Diamond sample) has ~",tag='cl-p')
import theme2 as TH
_i=shell.find('IC={"V"');IC,_=json.JSONDecoder().raw_decode(shell[_i+3:])
SNAP=json.load(open(DATA/'snap.json'))
books={k:TH.book(k,v,SNAP,IC) for k,v in books.items()}
shell=TH.shell(shell)
import v3 as V3
books={k:V3.book(k,v) for k,v in books.items()}
shell=V3.shell(shell)
import v32 as V32
books={k:V32.book(k,v) for k,v in books.items()}
shell=V32.shell(shell)
import rune_icons as RI
import public_scrub as PS
books={k:RI.book(k,v) for k,v in books.items()}
books={k:PS.scrub(v) for k,v in books.items()}
shell=PS.scrub(shell)
# packed BLOBS stay slim (books read parent.RI); disk copies embed icons for standalone / verify
for k,v in books.items(): open(BOOKS/f'{k}.html','w',encoding='utf-8').write(RI.inject_ri(v))
m=re.search(r'const BLOBS=(\{.*?\});',shell,re.S)
blobs={k:pack(books[k]) for k in ['panth','ryze','jayce']}
ver='v3-'+hashlib.sha1(''.join(blobs.values()).encode()).hexdigest()[:10]
shell=shell[:m.start()]+'const BLOBS='+json.dumps(blobs)+';'+shell[m.end():]
shell=rep(shell,"const BOOK_V='e00cd5c70c06';",f"const BOOK_V='{ver}';",tag='shell')
shell=RI.shell(shell)
os.makedirs(os.path.dirname(OUT),exist_ok=True)
open(OUT,'w',encoding='utf-8').write(shell)
print('wrote',OUT,len(shell),ver,'patches',len(LOG))
