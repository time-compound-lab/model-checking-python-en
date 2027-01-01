"""Check the 60 "Book" buttons written by the AIs, following every possible interleaving (Chapters 3 and 8).
No limit on steps. A paused function is identified by the line it stopped at and the values of its variables,
so loops that wait forever can be followed too."""
import re,sys,collections
from pathlib import Path
R=Path(__file__).resolve().parent.parent/'research/ai_button/replies'
def code_of(f):
    t=f.read_text(encoding="utf-8"); m=re.search(r"```(?:python)?\n(.*?)```",t,re.S); return m.group(1) if m else t
def chain(g):
    k=[]
    while g is not None and hasattr(g,'gi_frame') and g.gi_frame:
        k.append((g.gi_frame.f_lasti,tuple(sorted((a,repr(b)) for a,b in g.gi_frame.f_locals.items() if not callable(b) and 'generator' not in repr(b))))); g=g.gi_yieldfrom
    return tuple(k)
def look(f,me,rep):
    import uuid,itertools
    c=itertools.count(); uuid.uuid4=lambda: type('U',(),{'hex':me+str(next(c)),'__str__':lambda s:s.hex})()
    g=f(me)
    try:
        a=next(g)
        for r in rep:a=g.send(r)
        return a,chain(g)
    except StopIteration as e: return ('done',e.value),('done',e.value)
def explore(f,cap=20000,hist=None):
    start=((),(look(f,'A',())[1],look(f,'B',())[1])); past={('A',start[1][0]):(),('B',start[1][1]):()}
    seen={start:None}; todo=[start]; edges={}
    for w in todo:
        db,loc=w; edges[w]=[]
        for i,me in enumerate('AB'):
            rep=past[me,loc[i]]; a,_=look(f,me,rep)
            if a[0]=='done': continue
            d=dict(db); 
            if a[0]=='read': r=d.get(a[1])
            elif a[0]=='write': d[a[1]]=a[2]; r=None
            elif a[0]=='swap':
                r=d.get(a[1])==a[2]
                if r:d[a[1]]=a[3]
            else: raise ValueError(a)
            l=look(f,me,rep+(r,))[1]; past.setdefault((me,l),rep+(r,))
            nl=list(loc);nl[i]=l
            v=(tuple(sorted(d.items(),key=str)),tuple(nl)); edges[w].append((me+' '+a[0]+' '+str(a[1]),v))
            if v not in seen: seen[v]=(w,me+' '+a[0]+' '+str(a[1])); todo.append(v)
            if len(seen)>cap: return None
    ends=[w for w in seen if all(l[0]=='done' for l in w[1])]
    def path(w):
        p=[]
        while seen[w]: w,n=seen[w]; p.append(n)
        return p[::-1]
    both=[w for w in ends if all(l[1] is True for l in w[1])]
    none=[w for w in ends if not any(l[1] is True for l in w[1])]
    # can it always finish? states from which no end is reachable
    rev=collections.defaultdict(list)
    for a,es in edges.items():
        for _,b in es: rev[b].append(a)
    ok=set(ends);st=list(ends)
    while st:
        for p in rev[st.pop()]:
            if p not in ok: ok.add(p);st.append(p)
    stuck=[w for w in seen if w not in ok]
    # waits: cycle = loop exists
    color={}
    import itertools
    def solo(me):  # other frozen: from some state, me alone can't finish
        i='AB'.index(me); n=0
        for w in seen:
            cur=w;vis=set()
            while cur[1][i][0]!='done':
                if cur in vis: return True
                vis.add(cur); cur=next(b for nme,b in edges[cur] if nme[0]==me)
        return False
    return dict(n=len(seen),both=path(both[0]) if both else None,none=path(none[0]) if none else None,stuck=len(stuck),wait=solo('A') or solo('B'))
def world(f):
    """In the form refute (Chapter 9) takes: first world, moves, marks ("moves A" = A just moved, "done A" = A is done)"""
    past={}
    first=[look(f,m,())[1] for m in "AB"]
    for m,l in zip("AB",first): past[m,l]=()
    def nexts(w):
        db,loc,_=w; out=[]
        for i,me in enumerate("AB"):
            a,_=look(f,me,past[me,loc[i]])
            if a[0]=="done": continue
            d=dict(db); r=None
            if a[0]=="read": r=d.get(a[1])
            elif a[0]=="write": d[a[1]]=a[2]
            else:
                r=d.get(a[1])==a[2]
                if r: d[a[1]]=a[3]
            l=look(f,me,past[me,loc[i]]+(r,))[1]; past.setdefault((me,l),past[me,loc[i]]+(r,))
            nl=list(loc);nl[i]=l; out.append((me+' '+a[0]+' '+str(a[1]),(tuple(sorted(d.items(),key=str)),tuple(nl),me)))
        return out or [("end",(db,loc,"-"))]
    def marks(w): return {"moves "+w[2]}|{"done "+m for m,l in zip("AB",w[1]) if l[0]=="done"}
    return ((),tuple(first),"-"),nexts,marks


if __name__=='__main__':
    for k in '123':
        for m in ('sonnet','haiku'):
            for f in sorted(R.glob(f'*{m}*/{k}_*.txt')):
                ns={}
                try:
                    exec(code_of(f),ns); r=explore(ns['reserve'])
                except Exception as e: r=repr(e)[:150]
                if isinstance(r,dict): print(k,m,f.stem,r['n'],'both got it' if r['both'] else '','nobody got it' if r['none'] else '','stuck' if r['stuck'] else '','waits for the other' if r['wait'] else '', len(r['none'] or r['both'] or []))
                else: print(k,m,f.stem,r)
