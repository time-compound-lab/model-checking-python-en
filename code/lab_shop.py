"""Check the 100 online-order systems written by the AIs, with a checker written separately from the book's (Chapter 5)."""
import re,sys,collections
from pathlib import Path
from lab_button import code_of
R=Path(__file__).resolve().parent.parent/'research/ai_shop/replies'
def nexts(step,w,orders,ret):
    st,log=w; c=collections.Counter(dict(log)); out=[]
    def add(name,ev,f):
        d=c.copy(); d[f]+=1; n=st
        if ev:
            n,o=step(st,ev)
            for x in o:d[tuple(x)]+=1
        out.append((name,(n,frozenset((k,v) for k,v in d.items() if v))))
    for i in orders:
        g=lambda k:c[k,i]
        if not g('order'): add(f'{i} order',('order',i),('order',i))
        if g('order') and not g('cancel'): add(f'{i} cancel',('cancel',i),('cancel',i))
        if g('pays')<min(1,g('bill')): add(f'{i} pays',('payment',i),('pays',i))
        if g('pays') and not g('repeat'): add(f'{i} repeat',('payment',i),('repeat',i))
        left=g('ship')-g('sends')-g('halts')
        if left>0: add(f'{i} sends',None,('sends',i))
        if left>0 and g('stop')>g('halts'): add(f'{i} halts',None,('halts',i))
        if g('sends')>g('shipped'): add(f'{i} shipped',('shipped',i),('shipped',i))
        if g('halts')>g('stopped'): add(f'{i} stopped',('stopped',i),('stopped',i))
        if ret and g('sends')>g('sends back'): add(f'{i} sends back',None,('sends back',i))
        if ret and g('sends back')>g('returned'): add(f'{i} returned',('returned',i),('returned',i))
    return out
def judge(w,orders):
    c=collections.Counter(dict(w[1])); b=set(); g=lambda k,i:c[k,i]
    if sum(g('ship',i)-g('halts',i)-g('sends back',i) for i in orders)>1: b.add('1 asked too many')
    for i in orders:
        if g('ship',i)>g('pays',i): b.add('2 shipped unpaid')
        if g('sends',i)-g('sends back',i)+g('refund',i)>g('pays',i): b.add('3 keeps both')
    quiet=all(g('ship',i)==g('sends',i)+g('halts',i) and g('sends',i)==g('shipped',i) and g('halts',i)==g('stopped',i) and g('sends back',i)==g('returned',i) for i in orders)
    if quiet:
        for i in orders:
            if g('sends',i)-g('sends back',i)+g('refund',i)<g('pays',i): b.add('3 gets neither')
    for i in orders:
        if g('pays',i) and g('refund',i) and not g('cancel',i) and not g('sends',i): b.add('x paid but no item')
    return b
def explore(init,step,orders=(1,2),ret=False,cap=300000):
    s=(init,frozenset()); seen={s:None}; todo=[s]; first={}
    def path(w):
        p=[]
        while seen[w]: w,n=seen[w];p.append(n)
        return p[::-1]
    for w in todo:
        for b in judge(w,orders): first.setdefault(b,path(w))
        c=collections.Counter(dict(w[1])); g=lambda k,i:c[k,i]
        if '4 will not sell' not in first and all(g('sends',i)==g('shipped',i) for i in orders) and all(g('ship',i)==g('halts',i)+g('sends back',i) and g('halts',i)==g('stopped',i) and g('sends back',i)==g('returned',i) and (g('cancel',i) or g('decline',i) or g('ship',i) or not g('order',i)) for i in orders):
            if ('bill',9) not in step(w[0],('order',9))[1]: first['4 will not sell']=path(w)
        for n,v in nexts(step,w,orders,ret):
            if v not in seen: seen[v]=(w,n);todo.append(v)
        if len(seen)>cap: return first,-1
    return first,len(seen)
if __name__=='__main__':
    for k in sys.argv[1]:
        for m in ('sonnet','haiku'):
            for f in sorted(R.glob(f'*{m}*/{k}_*.txt')):
                ns={};exec(code_of(f),ns)
                try: r,n=explore(ns['INIT'],ns['step'],ret=k in '345')
                except Exception as e: print(k,m,f.stem,repr(e));continue
                print(k,m,f.stem,n,{a:', '.join(b) for a,b in sorted(r.items())},flush=True)
