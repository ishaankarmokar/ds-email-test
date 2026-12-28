import sys, json, re, math
from collections import defaultdict
STOP=set("the a an to of in on at for and or is are be do does did doing how where what when which who whom this that these those your you i we they it its with as by from can could should would will shall may might must about into if then else than there here video videos show shows showed explain explained explains use used using please want need get got make making done".split())
def toks(s): return [w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w)>2 and w not in STOP]
def main():
    idx=json.load(open(sys.argv[1]))
    q=' '.join(sys.argv[2:]); qt=set(toks(q))
    if not qt: print(json.dumps({"question":q,"links":[]})); return
    seglist=[]; df={}
    for vid,v in idx.items():
        for t,text in v['seg']:
            ws=set(toks(text)); seglist.append((vid,t,ws))
            for w in ws:
                if w in qt: df[w]=df.get(w,0)+1
    N=len(seglist) or 1
    idf={w:math.log(1+N/(1+df.get(w,0))) for w in qt}
    byvid=defaultdict(list)
    for s in seglist: byvid[s[0]].append(s)
    W=3
    best={}
    for vid,segs in byvid.items():
        segs.sort(key=lambda s:s[1])
        titleset=set(toks(idx[vid].get('title','')))
        tbonus=sum(idf[w] for w in qt if w in titleset)*1.0
        vbest=None
        for i in range(len(segs)):
            win=segs[i:i+W]; words=set()
            for _,_,ws in win: words|=ws
            matched=[w for w in qt if w in words]
            if not matched: continue
            cov=len(matched)
            score=(cov*cov)*sum(idf[w] for w in matched)
            if vbest is None or score>vbest[0]: vbest=(score,win[0][1])
        if vbest is None: continue
        best[vid]=(vbest[0]+tbonus, vbest[1])
    ranked=sorted(best.items(), key=lambda kv:-kv[1][0])[:5]
    links=[f"https://www.youtube.com/watch?v={vid}&t={max(0,int(t)-8)}s" for vid,(sc,t) in ranked]
    print(json.dumps({"question":q,"links":links}))
if __name__=='__main__': main()
