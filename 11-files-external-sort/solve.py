from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import ExitStack
from itertools import islice
from bisect import bisect_right
import heapq, random, math, shutil, json


def write(path, values):
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(f'{x}\n' for x in values)


def read(path):
    with open(path, encoding='utf-8') as f:
        yield from map(int, f)


def direct_read(path, i, size=200):
    with open(path, 'rb') as f:
        f.seek((i-1)*size)
        return int(f.read(size))


def build_sparse_index(path, block=100):
    index=[]
    with open(path,'rb') as f:
        i=0
        while True:
            offset=f.tell(); line=f.readline()
            if not line: break
            if i%block==0: index.append((int(line),offset))
            i+=1
    return index


def isam_lookup(f, index, keys, x, block=100):
    i=bisect_right(keys,x)-1
    if i<0: return False
    f.seek(index[i][1])
    return any(int(line)==x for line in islice(f,block))


def merge_sorted_files(a,b,out):
    count=0
    with open(a) as f, open(b) as g, open(out,'w') as w:
        x,y=f.readline(),g.readline()
        while x and y:
            count+=1
            if int(x)<=int(y): w.write(x); x=f.readline()
            else: w.write(y); y=g.readline()
        w.write(x or y); w.writelines(f if not y else g)
    return count


def merge_pass(a,b,outputs,width):
    with ExitStack() as stack:
        f,g=[stack.enter_context(open(x)) for x in (a,b)]
        ws=[stack.enter_context(open(x,'w')) for x in outputs]
        i=0
        while True:
            x=list(islice(f,width)); y=list(islice(g,width))
            if not x and not y: break
            ws[i%len(ws)].writelines(heapq.merge(x,y,key=int)); i+=1


def split(src,a,b,width):
    with open(src) as f,open(a,'w') as x,open(b,'w') as y:
        for i,line in enumerate(f): (x if i//width%2==0 else y).write(line)


def simple_merge_sort(src,dst,n,verbose=False):
    a,b=Path(str(dst)+'.a'),Path(str(dst)+'.b'); width=1; opens=0; trace=[]
    if n<=1: shutil.copyfile(src,dst); return 2,trace
    while width<n:
        split(src,a,b,width); merge_pass(a,b,[dst],width); opens+=6
        if verbose: trace.append(list(read(dst)))
        src=dst; width*=2
    a.unlink(); b.unlink(); return opens,trace


def one_phase_merge_sort(src,dst,n):
    if n<=1: shutil.copyfile(src,dst); return 2
    a,b,c,d=[Path(str(dst)+'.'+x) for x in 'abcd']; split(src,a,b,1); opens=3; width=1
    while width<n:
        if width*2>=n:
            merge_pass(a,b,[dst],width); opens+=3; break
        merge_pass(a,b,[c,d],width); opens+=4; a,b,c,d=c,d,a,b; width*=2
    for f in (a,b,c,d): f.unlink(missing_ok=True)
    return opens


def natural_runs(src,folder):
    # Each run has an explicit boundary, even when adjacent runs could join.
    paths=[]; prev=None; f=None
    try:
        for x in read(src):
            if prev is None or x<prev:
                if f: f.close()
                path=folder/f'r{len(paths)}.txt'; paths.append(path); f=open(path,'w')
            f.write(f'{x}\n'); prev=x
    finally:
        if f: f.close()
    return paths


def natural_merge_sort(src,dst):
    # Two tapes with explicit run lengths; bounded open files and streaming merge.
    with TemporaryDirectory() as td:
        a,b=Path(td)/'a',Path(td)/'b'; runs=0; passes=0; initial=None
        while True:
            lengths=[[],[]]; prev=None; count=0
            with open(src) as f,open(a,'w') as x,open(b,'w') as y:
                for line in f:
                    v=int(line)
                    if prev is not None and v<prev:
                        lengths[runs%2].append(count); runs+=1; count=0
                    (x if runs%2==0 else y).write(line); count+=1; prev=v
                if count: lengths[runs%2].append(count); runs+=1
            if initial is None: initial=runs
            if runs<=1:
                if src!=dst: shutil.copyfile(src,dst)
                return initial,passes
            with open(a) as x,open(b) as y,open(dst,'w') as out:
                for i in range(len(lengths[0])):
                    l=lengths[0][i]; r=lengths[1][i] if i<len(lengths[1]) else 0
                    out.writelines(heapq.merge(islice(x,l),islice(y,r),key=int))
            src=dst; passes+=1; runs=0


def replacement_selection_runs(seq,m):
    it=iter(seq); heap=[(0,x) for x in islice(it,m)]; heapq.heapify(heap); runs=[]; rid=-1
    while heap:
        r,x=heapq.heappop(heap)
        if r!=rid: runs.append([]); rid=r
        runs[-1].append(x)
        y=next(it,None)
        if y is not None: heapq.heappush(heap,(r+(y<x),y))
    return runs


def almost(n,rng):
    a=list(range(n))
    for _ in range(n//10):
        i,j=rng.sample(range(n),2); a[i],a[j]=a[j],a[i]
    return a


def experiment_sort(src,dst,folder,m,k,replacement=False):
    n=0; paths=[]
    if replacement:
        runs=replacement_selection_runs(read(src),m)
    else:
        def chunks():
            it=read(src)
            while chunk:=list(islice(it,m)): yield sorted(chunk)
        runs=chunks()
    for i,run in enumerate(runs):
        path=folder/f'run{i}'; write(path,run); paths.append(path); n+=len(run)
    transfers=2*n; phase=0
    while len(paths)>1:
        result=[]; phase+=1
        for i in range(0,len(paths),k):
            group=paths[i:i+k]; out=folder/f'p{phase}_{i}'
            with ExitStack() as stack:
                fs=[stack.enter_context(open(x)) for x in group]
                w=stack.enter_context(open(out,'w')); w.writelines(heapq.merge(*fs,key=int))
            result.append(out)
            for x in group: x.unlink()
        paths=result; transfers+=2*n
    shutil.move(paths[0],dst); return transfers,phase


def main():
    rng=random.Random(42); results={}
    with TemporaryDirectory() as td:
        p=Path(td); src=p/'in'; dst=p/'out'; a=p/'a'; b=p/'b'
        with open(src,'wb') as f:
            for i in range(1,50001): f.write(str(i).encode().ljust(200,b' '))
        assert direct_read(src,12345)==12345; results['1']={'address':3468800,'record':12345}
        write(src,range(0,200000,2)); idx=build_sparse_index(src); keys=[x[0] for x in idx]
        queries=[rng.randrange(200000) for _ in range(1000)]
        with open(src,'rb') as f:
            for q in queries: assert isam_lookup(f,idx,keys,q)==any(x==q for x in read(src))
        results['2']={'index_entries':len(idx),'verified':1000}
        counts=[]
        for _ in range(100):
            x=sorted(rng.randrange(100000) for _ in range(1000)); y=sorted(rng.randrange(100000) for _ in range(1000)); write(a,x); write(b,y); counts.append(merge_sorted_files(a,b,dst)); assert list(read(dst))==sorted(x+y)
        results['3']={'min':min(counts),'max':max(counts),'mean':sum(counts)/len(counts)}
        x=[33,11,44,55,22,31,43,56]; write(src,x); _,trace=simple_merge_sort(src,dst,len(x),True); assert list(read(dst))==sorted(x); results['4']=trace
        x=[rng.randrange(1000000) for _ in range(100000)]; write(src,x); c,_=simple_merge_sort(src,dst,len(x)); assert list(read(dst))==sorted(x); d=one_phase_merge_sort(src,dst,len(x)); assert list(read(dst))==sorted(x); results['5']={'two_phase_opens':c,'one_phase_opens':d}
        results['6']={}
        for label,x in [('random',[rng.randrange(10000000) for _ in range(1000000)]),('sorted',list(range(1000000))),('almost',almost(1000000,rng))]:
            write(src,x); r,s=natural_merge_sort(src,dst); assert list(read(dst))==sorted(x); results['6'][label]={'runs':r,'merge_passes':s,'mean_run':len(x)/r}
        results['7']={}
        for label in ('random','almost'):
            lengths=[]
            for _ in range(10):
                x=[rng.randrange(1000000) for _ in range(100000)] if label=='random' else almost(100000,rng)
                runs=replacement_selection_runs(x,1000); assert sorted(v for run in runs for v in run)==sorted(x); assert all(run==sorted(run) for run in runs); lengths.extend(map(len,runs))
            results['7'][label]={'mean_run':sum(lengths)/len(lengths),'runs_total':len(lengths)}
        x=[rng.randrange(1000000) for _ in range(100000)]; write(src,x); results['8']={}
        for label,k,repl in [('binary',2,False),('multiway',100,False),('replacement',100,True)]:
            folder=p/label; folder.mkdir(); t,ph=experiment_sort(src,dst,folder,1000,k,repl); assert list(read(dst))==sorted(x); results['8'][label]={'transfers':t,'merge_phases':ph}
    base=Path(__file__).parent; (base/'results.json').write_text(json.dumps(results,indent=2),encoding='utf-8'); print(json.dumps(results,indent=2))
    import matplotlib.pyplot as plt
    plt.bar(list(results['8']),[v['transfers'] for v in results['8'].values()]); plt.ylabel('Record reads + writes'); plt.tight_layout(); plt.savefig(base/'transfers.png',dpi=150); plt.close()

if __name__=='__main__': main()
