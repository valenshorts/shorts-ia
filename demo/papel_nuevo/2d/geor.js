// Era el último de su especie y no la quiso poner: el Solitario George
// q = segundos desde que arranca la escena; K('palabra') = cuándo se dice; t = tiempo para que todo se mueva siempre.
// Buscar piezas hechas: python3 papel.py piezas <palabra> (y sumar el archivo a "libs" de papel.json)
function c1(q){const t=q+(TL.T[0]||0),K=(w,n)=>k(0,w,n);setcam(0,-10,L(1.04,1.12,ss(q/3)));sky([[0,'#64d6d8'],[1,'#0a3a62']]);layer(1,()=>{/* ESCRIBIR: hook */});vig(.3,'0,30,60')}
function c2(q){const t=q+(TL.T[1]||0),K=(w,n)=>k(1,w,n);setcam(0,-10,L(1.04,1.12,ss(q/3)));sky([[0,'#64d6d8'],[1,'#0a3a62']]);layer(1,()=>{/* ESCRIBIR: dato1 */});vig(.3,'0,30,60')}
function c3(q){const t=q+(TL.T[2]||0),K=(w,n)=>k(2,w,n);setcam(0,-10,L(1.04,1.12,ss(q/3)));sky([[0,'#64d6d8'],[1,'#0a3a62']]);layer(1,()=>{/* ESCRIBIR: dato2 */});vig(.3,'0,30,60')}
function c4(q){const t=q+(TL.T[3]||0),K=(w,n)=>k(3,w,n);setcam(0,-10,L(1.04,1.12,ss(q/3)));sky([[0,'#64d6d8'],[1,'#0a3a62']]);layer(1,()=>{/* ESCRIBIR: dato3 */});vig(.3,'0,30,60')}
function c5(q){const t=q+(TL.T[4]||0),K=(w,n)=>k(4,w,n);setcam(0,-10,L(1.04,1.12,ss(q/3)));sky([[0,'#64d6d8'],[1,'#0a3a62']]);layer(1,()=>{/* ESCRIBIR: dato4 */});vig(.3,'0,30,60')}
function c6(q){const t=q+(TL.T[5]||0),K=(w,n)=>k(5,w,n);setcam(0,-10,L(1.04,1.12,ss(q/3)));sky([[0,'#64d6d8'],[1,'#0a3a62']]);layer(1,()=>{/* ESCRIBIR: cierre */});vig(.3,'0,30,60')}
VID=pel([c1,c2,c3,c4,c5,c6],{col:'20,12,10'});
