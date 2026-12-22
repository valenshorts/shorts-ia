exec(open('entiende.py').read().split("for v in ('ping','mant'):")[0])
import difflib
for v in('ping','mant'):
    w=json.load(open(f'/home/claude/valenshorts/shorts-ia/demo/manual/{C[v]}/timeline.json'))['words']; ref=[];tm=[]
    for q in w:
        for z in N(q['x']): ref.append(z); tm.append(q['t'])
    for n in('voz','funk'):
        p=f'/home/claude/m/mz/{v}_funk_voz.wav' if n=='voz' else f'/home/claude/m/mz/{v}_funk.wav'; x,sr=sf.read(p,always_2d=True); mal=set(range(len(ref)))
        for desp in((0,2,4,6),(0,1,3,5,7)):   # dos cortes distintos: una palabra cuenta como perdida solo si falla en los dos
            c=[(T[v][i],T[v][min(i+2,8)]) for i in desp]; h=N(oir(x,sr,c)); ok=set()
            for b in difflib.SequenceMatcher(None,ref,h,autojunk=False).get_matching_blocks(): ok|=set(range(b.a,b.a+b.size))
            mal&=set(range(len(ref)))-ok
        print(v,n,f'{len(ref)-len(mal)}/{len(ref)}','no reconoce:',' '.join(f'{ref[i]}@{tm[i]:.1f}' for i in sorted(mal)))
