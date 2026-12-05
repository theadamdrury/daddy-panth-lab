import re,json,subprocess,sys
cj=json.loads(subprocess.run(["curl","-s","https://ddragon.leagueoflegends.com/cdn/16.23.1/data/en_US/champion.json"],capture_output=True,text=True).stdout)["data"]
IDN={int(v["key"]):v["name"] for v in cj.values()}
def load(url,fn):
    subprocess.run(["curl","-s","-m","40","-A","Mozilla/5.0",url,"-o",fn])
    h=open(fn,errors="ignore").read()
    j=json.loads(re.search(r'<script type="qwik/json">(.*?)</script>',h,re.S).group(1))
    return j["objs"]
def R(O,v,d=0,seen=None):
    if d>12: return v
    if isinstance(v,str) and re.fullmatch(r"[0-9a-z]+",v):
        i=int(v,36)
        if i<len(O): return R(O,O[i],d+1)
    if isinstance(v,list): return [R(O,x,d+1) for x in v]
    if isinstance(v,dict): return {k:R(O,x,d+1) for k,x in v.items()}
    return v
