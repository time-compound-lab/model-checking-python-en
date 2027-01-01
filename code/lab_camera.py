"""Check the 60 camera desks written by the AIs (Chapters 6 to 9)."""
import re,sys,collections
from pathlib import Path
from lab_button import code_of
R=Path(__file__).resolve().parent.parent/'research/ai_camera/replies'
def graph(init,step,cap=20000):
    s=(init,None,frozenset()); seen={s:None}; todo=[s]; E={}; bad=set()
    for w in todo:
        st,h,wait=w; E[w]=[]
        for p in 'ABC':
            evs=[]
            if p==h: evs.append('return')
            elif p in wait: evs.append('cancel')
            else: evs.append('ask')
            for e in evs:
                n,o=step(st,(e,p)); h2,w2=h,set(wait)
                if e=='return':h2=None
                if e=='cancel':w2.discard(p)
                if e=='ask':w2.add(p)
                for c,q in o:
                    if h2 is not None: bad.add('double loan')
                    if q not in w2: bad.add('lent to someone not waiting')
                    if q=='C' and w2&{'A','B'}: bad.add('member not first')
                    h2=q; w2.discard(q)
                if h2 is None and w2: bad.add('free but not lent')
                v=(n,h2,frozenset(w2)); E[w].append((e+' '+p,v))
                if v not in seen: seen[v]=w; todo.append(v)
                if len(seen)>cap: return None,bad
    return E,bad
def sccs(E,keep):
    idx={};low={};out=[];st=[];on=set();sys.setrecursionlimit(10**6)
    def go(v):
        idx[v]=low[v]=len(idx);st.append(v);on.add(v)
        for _,u in E[v]:
            if u not in keep: continue
            if u not in idx: go(u);low[v]=min(low[v],low[u])
            elif u in on: low[v]=min(low[v],idx[u])
        if low[v]==idx[v]:
            c=set()
            while True:
                u=st.pop();on.discard(u);c.add(u)
                if u==v:break
            out.append(c)
    for v in keep:
        if v not in idx: go(v)
    return out
def starve(E,p):
    # p waits forever, all borrowers always return (each holder period finite): cycle inside waiting(p) with a return
    keep={w for w in E if p in w[2]}
    for c in sccs(E,keep):
        if any(n.startswith('return') and u in c for v in c for n,u in E[v]): return True
    return False
def maxskip(E,p='C'):
    # longest run of lends to members while p waits
    keep={w for w in E if p in w[2]}
    import functools
    best={w:0 for w in keep}
    for r in range(12):
        ch=False
        for w in keep:
            for n,u in E[w]:
                if u in keep:
                    k=best[u]+(u[1]!=w[1] and u[1] is not None)
                    if k>best[w]:best[w]=k;ch=True
        if not ch:return max(best.values())
    return 'no limit'
if __name__=='__main__':
    for k in '123':
        for m in ('sonnet','haiku'):
            for f in sorted(R.glob(f'*{m}*/{k}_*.txt')):
                ns={};exec(code_of(f),ns)
                E,b=graph(ns['INIT'],ns['step'])
                if E is None: print(k,m,f.stem,'states never end',b);continue
                print(k,m,f.stem,len(E),sorted(b),''.join(p for p in 'ABC' if starve(E,p)),maxskip(E))
