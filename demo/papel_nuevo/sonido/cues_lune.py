exec(open('/home/claude/m/lib_absu.py').read())
def _todo():
    # 0 noticiero
    pum(.02,-3); z('fanfarria',.02,-9,.7); z('sirena',.05,-15,.8); a=P(0,'forro'); pum(a,-3); z('papelr',a+.05,-8,.4); z('buzzer',a+.02,-13,.25); b=P(0,'se'); z('tela',b,-6,.35); ad('scratch',b+.05,-12,dur=.2); ad('plop',b+.52,-4); c=P(0,'lunes'); corte(c,-9); z('risas',c+.05,-11,.55); rafaga('paso_1',c+.05,T[1]-.05,.13,-7,1.1,.08); z('sirena',c,-12,.6)
    # 1
    z('foto_1',T[1],-5); amb('zumbido',T[1],T[1]+.9,-21); rafaga('ojota',T[1]+.1,T[1]+.95,.28,-9); d=P(1,'disfrazado'); entra(d,-7); z('regalo',d,-9,.4); ad('trompeta',d+.1,-13,dur=.5,fo=.1); e=P(1,'sábado'); corte(e,-10); rafaga('kick',e+.02,e+.6,.24,-5); z('chinchin',e+.1,-9,.4); f=P(1,'Con'); rafaga('ojota',f+.05,f+.75,.24,-1,.75,.08,2); amb('olasr',f,T[2]-.02,-15)
    # 2
    z('tose',T[2]+.02,-3,.5); z('spray',T[2]+.12,-8,.5); g=P(2,'martes'); entra(g,-9); z('burbujas',g,-8,.6); amb('moscas',g,g+.6,-15); h=P(2,'El'); corte(h,-10); z('perro',h+.05,-8,.4); z('perro',h+.42,-9,.3); i=P(2,'laburar'); z('fuego',i,-7,.45); z('ronquido',i,-5,.45); j=P(2,'pide'); rafaga('golpe',j,j+.3,.105,-4,1,.05); rafaga('cucharita',j,j+.3,.105,-7); k_=P(2,'asado'); pum(k_,-5); z('parrilla',k_,-4,.75); z('aah',k_+.15,-9,.5)
    # 3
    corte(T[3],-10); rafaga('foto_2',T[3]+.05,T[3]+1.0,.19,-10,1,.1); z('sirena',T[3],-17,.8); l=P(3,'jueves'); pum(l,-3); rafaga('tambor',l+.05,l+.4,.12,-8); m=P(3,'negociar'); z('puerta',m,-6,.4); z('tension',m+.05,-9,.6); rafaga('latido',m+.1,m+.65,.27,-3); n=P(3,'Se'); rafaga('chomp',n,n+.4,.12,-1,.8,.06); z('rugido',n,-10,.4); o=P(3,'comieron')+.12; ad('eructo',o+.08,-2); rafaga('papel',o,o+.3,.12,-10)
    # 4
    corte(T[4],-11); rafaga('juguete_1',T[4]+.05,T[4]+.5,.06,-10,1.4,.1); p=P(4,'días')-.02; rafaga('foto_1',p,p+.6,.13,-4,1,.05,5); q=P(4,'Cuatro'); z('sube',q+.08,-6,.35); z('grito',q+.1,-9,.4); ad('pop',q+.42,-6); r=P(4,'Hay'); rafaga('timbre',r+.02,r+.75,.34,-6,1,0,1,dur=.24,fo=.04); s=P(4,'contesta')-.12; z('ronquido',s+.02,-3,.75); rafaga('clinkv',s+.1,s+.5,.2,-11)
    # 5
    amb('grillos',T[5],T[5]+.75,-13); z('chirrido',T[5]+.05,-9,.5); t=P(5,'suelto')-.1; pum(t,-4); z('jadeo',t,-5,.6); z('braam',t,-11,.6); u=P(5,'no'); rafaga('trote_1',u,u+.55,.09,-6,1.2,.05); z('errorr',u+.1,-10,.35); v=P(5,'hacete'); z('caida',v,-10,.15); ad('golpe',v+.12,0,pk=True); z('ronquido',v+.2,-7,.4); w=P(5,'dormido')-.05; z('suspiro',w,-9,.3); ad('ding',w+.32,-9,r=1.6); z('ronquido',w+.6,-6,.35)
    # 6
    z('slide',T[6],-9,.25); z('papelr',T[6]+.02,-8,.35); x=P(6,'vos'); corte(x,-13); z('ronca',x+.05,-4,.7); rafaga('tictac',x,x+.75,.36,-10,1,0,1,dur=.3); y=P(6,'siempre')+.1; entra(y,-8); amb('mosca',y,y+.8,-12); ad('gota_1',y+.45,-5); aa=P(6,'Hace')
    for i_ in range(4): ad('sweep',aa+i_*.27,-9,r=1+.1*i_)
    rafaga('hoja_1',aa,aa+1.0,.09,-9); z('sube',aa+.1,-16,.8)
    bb=P(6,'nadie'); corte(bb,-11); z('aleteo',bb+.02,-6,.35); z('tela',bb+.1,-9,.25); cc=P(6,'nota')+.12; ad('sello',cc,-6); ad('buzzer',cc+.35,-13,dur=.2,fo=.05); dd=P(6,'diferencia')+.42; z('slide',dd,-10,.3); z('resorte',dd+.3,-9,.3); z('ronquido',dd+.45,-5,.5); z('risitas',dd+.5,-15,.4)
_todo()
