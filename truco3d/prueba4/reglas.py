ORDEN = ["1e","1b","7e","7o",["3e","3b","3o","3c"],["2e","2b","2o","2c"],["1c","1o"],["12e","12b","12o","12c"],["11e","11b","11o","11c"],["10e","10b","10o","10c"],["7c","7b"],["6e","6b","6o","6c"],["5e","5b","5o","5c"],["4e","4b","4o","4c"]]
RANGO={}
for i,g in enumerate(ORDEN):
    for c in (g if isinstance(g,list) else [g]): RANGO[c]=100-i
def val(c): return int(c[:-1])
def envido(m):
    best=0
    for p in "ebco":
        vs=sorted([val(c) if val(c)<10 else 0 for c in m if c[-1]==p],reverse=True)
        if len(vs)>=2: best=max(best,20+vs[0]+vs[1])
        elif vs: best=max(best,vs[0])
    return best
MAZO=[f"{n}{p}" for p in "ebco" for n in (1,2,3,4,5,6,7,10,11,12)]
