import json,re
s=open('subs.js').read(); i=s.index('\n'); open('estilos.js','w').write(s[i+1:])
R='/home/claude/valenshorts/shorts-ia/demo/manual/'
rep={'puta':'p*ta','boludo':'b*ludo','forro':'f*rro','concha':'c*ncha','mierda':'m*erda','pelotudo':'pel*tudo'}
P="El ^pingüino es|el hijo de ^puta|que caga a ^presión,|y no es joda.|Para no ensuciar|el ^nido,|levanta la ^cola|y la tira|para ^afuera,|el muy ^forro.|Un estudio calculó|que la puede tirar|a más de un ^metro,|la concha de la ^lora.|Por eso el nido|queda ^limpito|y alrededor queda|todo pintado de ^caca,|como un ^sol,|el sorete.|Hay colonias|con tanta ^caca|que se ven|desde el ^espacio,|la puta madre.|Y para levantarse|una ^mina|le regala una ^piedra|que muchas veces|le ^afanó al vecino,|el chanta.|Todo eso|vestido de ^frac,|como si fuera|a un ^casamiento,|cabeza de ^termo.|No vuela,|caga a un ^metro|y tiene más ^levante|que vos,|^pelotudo."
Q="Este hijo de ^puta|mide diez ^centímetros|y te rompe un vidrio|de un ^sopapo.|El camarón ^mantis|tira una ^piña|con la aceleración|de una ^bala|calibre 22,|la concha de la ^lora.|Es tan rápida|que el agua|hace una ^burbuja|que explota|a miles de ^grados,|forro de mierda.|O sea,|el pobre ^caracol|se come dos golpes:|la ^piña|y la ^explosión.|Pobre gil.|Hay acuarios|que lo meten|en peceras ^especiales|porque revienta|el ^vidrio,|el sorete.|Y tiene hasta|^dieciséis tipos|de receptores de color|en los ojos.|Vos tenés ^tres,|cabeza de termo.|Pero un estudio|mostró que distingue|los ^colores|peor que ^vos,|el muy chanta.|Diez centímetros,|piña de ^bala|y no sabe qué es|el ^rojo.|Igual te caga|a ^trompadas,|pelotudo."
for d,tx,o in(('pinguino_1912',P,'d_ping.js'),('camaron_mantis_1912',Q,'d_mant.js')):
    W=json.load(open(R+d+'/timeline.json'))['words'];k=0;O=[]
    for g in tx.split('|'):
        c=[]
        for w in g.split():
            x=W[k];k+=1; assert x['x'].strip(',.:')==w.strip('^,.:'),(x['x'],w)
            b=w.strip('^,.:'); b=rep.get(b,b); c.append([b,round(x['t'],3),round(x['e'],3),int(w[0]=='^')])
        O.append({'a':c[0][1],'w':c})
    assert k==len(W)
    for i,c in enumerate(O):
        e=c['w'][-1][2]; n=O[i+1]['a'] if i+1<len(O) else 99; c['b']=round(n if n-e<.6 else e+.4,3)
    open(o,'w').write('const SUB='+json.dumps(O,ensure_ascii=False)+';')
