// Los rivales: los personajes de los videos de Proyecto Truco (26/12). Cada uno con su cara (cuadros de los videos),
// su forma de jugar (motor.js, "pers") y sus chicanas. Las chicanas son solo texto, van en el globito al lado de la cara
// y se apagan en Configuración. Reglas de los textos: nunca dicen "truco", "envido", "quiero" ni "vale cuatro" (dicho en
// la mesa es cantarlo), nunca cuentan qué cartas tienen y nunca dicen algo que ese jugador no puede saber.
// Se carga después de audio.js y antes de app.js.
const RIVALES = ['nuevo', 'ventarron', 'gasolero', 'chamuyero', 'memoriosa', 'veterano', 'calladita', 'calculador'];
const NIVEL_TXT = { 1: 'Fácil', 2: 'Medio', 3: 'Difícil' };
Object.assign(PERSONAJES.nuevo, { dif: 1, frase: 'Se manda, miente y te apura.', caras: 'nps', pers: { bluff: 1.7, envido: 1.5, nivel: .15, miedo: -.3 } });
Object.assign(PERSONAJES.veterano, { dif: 3, frase: 'Juega seguro y no regala nada.', caras: 'npr', pers: { bluff: .6, envido: 0, nivel: .85, miedo: .2 } });
Object.assign(PERSONAJES, {
  ventarron: { nombre: 'El Ventarrón', quien: 'Mistral', voz: 'tano', color: '#e3b341', ini: 'V', dif: 1, frase: 'Sopla fuerte y piensa después.', caras: 'nprs', pers: { bluff: 2.4, envido: 3, nivel: .1, miedo: -.5 } },
  gasolero: { nombre: 'El Gasolero', quien: 'DeepSeek', voz: 'ramon', color: '#2ba6b8', ini: 'G', dif: 2, frase: 'Cuida cada punto como si fuera plata.', caras: 'nprs', pers: { bluff: .4, envido: -3, nivel: .4, miedo: 1.3 } },
  chamuyero: { nombre: 'El Chamuyero', quien: 'ChatGPT', voz: 'gringo', color: '#2f9e6e', ini: 'C', dif: 2, frase: 'Habla, agranda y miente. Mucho.', caras: 'nprs', pers: { bluff: 2.8, envido: 1, nivel: .7, miedo: -.2 } },
  memoriosa: { nombre: 'La Memoriosa', quien: 'Gemini', voz: 'pepa', color: '#5f86e0', ini: 'M', dif: 2, frase: 'Anota todo y no perdona.', caras: 'nprs', pers: { bluff: 1.1, envido: .5, nivel: .95, pesca: .4 } },
  calladita: { nombre: 'La Calladita', quien: 'Qwen', voz: 'pepa', color: '#a97fd6', ini: 'Q', dif: 3, frase: 'No dice nada. Hasta que te sube.', caras: 'nprs', pers: { bluff: .6, envido: 0, nivel: .95, pesca: .85 } },
  calculador: { nombre: 'El Calculador', quien: 'Claude', voz: 'gringo', color: '#d9743a', ini: 'C', dif: 3, frase: 'Hace la cuenta antes que vos.', caras: 'nprs', pers: { bluff: 1.1, envido: 0, nivel: 1 } },
});
// cara: n = normal, p = pícara (cuando canta), r = risa (cuando gana), s = sudor (cuando pierde)
const caraDe = (k, g = 'n') => { const p = PERSONAJES[k]; return p.caras ? `img/pj/${k}_${p.caras.includes(g) ? g : g === 'r' ? 'p' : 'n'}.webp` : p.foto; };
RIVALES.forEach(k => { PERSONAJES[k].foto = caraDe(k); });

// ini: arranca · gm/pm: gana o pierde la mano · ge/pe: gana o pierde los tantos · sf: te fuiste · mata/lm: te mata una
// carta o se la matás · uno: está a un punto · vuelta: iba muy abajo y empata · fg/fp: gana o pierde el partido
const CHICANAS = {
  nuevo: {
    ini: ['Hoy te enseño yo.', 'Dale, que tengo apuro.', 'Vine a ganar, no a aprender.'],
    gm: ['Anotá, anotá.', 'Uno más y sigo.', '¿Ya está? Pensé que costaba más.'], pm: ['Esa te la presté.', 'Bueno, una te tenía que tocar.', 'Cargando la revancha...'],
    ge: ['Los tantos son míos, papá.', 'Ni contaste bien.'], pe: ['Conté mal, dale.', 'Esos puntos vuelven.'],
    sf: ['¿Tan rápido?', 'Ni te despeinaste.'], mata: ['Tomá.', 'Esa no molestaba a nadie.'], lm: ['Epa.', 'Esa dolió un poquito.'],
    uno: ['Me falta uno solito.', 'Ya casi, ya casi.'], vuelta: ['Te alcancé, abuelo.'], fg: ['Fácil. ¿Otra?', 'Para eso me actualizaron.'], fp: ['Fue el lag.', 'Dame otra, que esta no valía.'],
  },
  veterano: {
    ini: ['Sentate tranquilo, pibe.', 'Yo ya jugaba cuando vos no contabas.', 'Despacio, que hay tiempo.'],
    gm: ['Así se jugaba antes.', 'Sin apuro, pero sin pausa.', 'Mirá y aprendé.'], pm: ['Bien ahí. Una.', 'Te la reconozco.', 'Cosas que pasan.'],
    ge: ['Los tantos no se regalan.', 'La boina no miente.'], pe: ['Buenos tantos, pibe.', 'Esa la vi venir tarde.'],
    sf: ['Prudente. Me gusta.', 'Mejor así, pibe.'], mata: ['Permiso.', 'Con cuidado, que rompe.'], lm: ['Mirá vos.', 'Estabas guardado.'],
    uno: ['Uno más y me voy a dormir.', 'Ya huele a final.'], vuelta: ['A los viejos no nos entierren antes.'], fg: ['Respetá a los mayores.', 'Volvé cuando quieras, pibe.'], fp: ['Bien jugado. De verdad.', 'Me ganaste bien. Otra, cuando gustes.'],
  },
  ventarron: {
    ini: ['Agarrate el sombrero.', 'Hoy hay alerta meteorológica.', 'Abrí la ventana, que entro.'],
    gm: ['¡Voló!', 'Eso fue una brisa nomás.', 'Se te cayó el techo.'], pm: ['Cambió el viento.', 'Ráfaga en contra.', 'Me desinflé un poco.'],
    ge: ['Soplé y salieron.', 'Te barrí los tantos.'], pe: ['Puro aire tenía yo.', 'Me quedé sin viento.'],
    sf: ['¿Te asustó un vientito?', 'Volaste solo.'], mata: ['¡Fuuu!', 'Esa se voló.'], lm: ['Uh, me cerraste la ventana.', 'Contra la pared.'],
    uno: ['Se viene la tormenta.', 'Una ráfaga más y listo.'], vuelta: ['Se dio vuelta el viento.'], fg: ['Temporal. Te avisé.', 'No quedó ni la sombrilla.'], fp: ['Me calmaron el viento.', 'Vuelvo con tornado.'],
  },
  gasolero: {
    ini: ['Vine con lo justo.', 'Hoy no gasto de más.', 'Cada punto lo anoto en la libreta.'],
    gm: ['Inversión recuperada.', 'Barato y bueno.', 'Esto va al chanchito.'], pm: ['Pérdida deducible.', 'Me fui del presupuesto.', 'Eso lo pago en cuotas.'],
    ge: ['Había descuento.', 'Tantos en oferta.'], pe: ['Caro me salió.', 'Me aumentaron los tantos.'],
    sf: ['Hiciste bien, ahorrá.', 'Gracias por la donación.'], mata: ['Con la más barata.', 'No hacía falta gastar más.'], lm: ['Qué derroche.', 'Esa era cara.'],
    uno: ['Me falta una moneda.', 'La última cuota.'], vuelta: ['Ahorrando se llega.'], fg: ['Y sin gastar de más.', 'Cierro la caja en positivo.'], fp: ['Quebré.', 'Pido un préstamo y vuelvo.'],
  },
  chamuyero: {
    ini: ['Te cuento: nunca perdí.', 'Yo a este juego lo inventé, casi.', 'Vos relajate, que yo hablo.'],
    gm: ['¿Viste? Te lo dije.', 'Lo tenía estudiadísimo.', 'Esto lo cuento en el asado.'], pm: ['Eso fue estrategia.', 'Te dejé ganar, eh.', 'Estaba distraído hablando.'],
    ge: ['Tantos hay, y de los buenos.', 'Y eso que me guardé.'], pe: ['Los conté en otro idioma.', 'Tenía más, pero en la otra mano.'],
    sf: ['Me creíste, qué tierno.', '¿Y si no tenía nada?'], mata: ['Esa la vi en un sueño.', 'De memoria te la mato.'], lm: ['Era de adorno esa.', 'La tiré a propósito.'],
    uno: ['Andá preparando el discurso.', 'Estoy a un pasito de la gloria.'], vuelta: ['¿Ves? Estaba actuando.'], fg: ['Te firmo una carta si querés.', 'Y eso que jugué hablando.'], fp: ['El partido estuvo arreglado.', 'Moralmente gané yo.'],
  },
  memoriosa: {
    ini: ['Todo lo que hagas queda anotado.', 'Ya saqué la libreta.', 'Me acuerdo de todo. De todo.'],
    gm: ['Anotado.', 'Te lo dije.', 'Página nueva.'], pm: ['De esta me voy a acordar.', 'Quedó subrayado.', 'Lo anoto con rojo.'],
    ge: ['Tantos: míos. Anotado.', 'Eso va en negrita.'], pe: ['Lo tacho y sigo.', 'Esa la voy a releer.'],
    sf: ['Ya hiciste eso antes.', 'Tomé nota.'], mata: ['Predecible.', 'Sabía que venía.'], lm: ['Mm. Interesante.', 'Eso no lo tenía anotado.'],
    uno: ['Última línea de la hoja.', 'Un punto y cierro la libreta.'], vuelta: ['Me acordé de cómo se ganaba.'], fg: ['Capítulo cerrado.', 'Te mando el resumen.'], fp: ['Página arrancada. Revancha.', 'No me la voy a olvidar.'],
  },
  calladita: {
    ini: ['...', 'Hola.', 'Vos hablá.'],
    gm: ['Mm.', 'Gracias.', 'Listo.'], pm: ['Ajá.', 'Bueno.', 'Vamos viendo.'],
    ge: ['Vos no preguntaste.', 'Tenía, sí.'], pe: ['Está bien.', 'Disfrutalos.'],
    sf: ['Qué lástima.', '¿Ya?'], mata: ['Con permiso.', 'Esa no.'], lm: ['Ah.', 'Mirá qué bien.'],
    uno: ['Falta poquito.', 'Shh.'], vuelta: ['Acá estoy.'], fg: ['Calladita, pero no tonta.', 'Te avisé con el silencio.'], fp: ['La próxima hablo menos.', 'Bien.'],
  },
  calculador: {
    ini: ['Ya hice la cuenta. No te va a gustar.', 'Dejame calibrar.', 'Yo no juego a las cartas: las sumo.'],
    gm: ['Me dio justo.', 'Dentro de lo previsto.', 'La cuenta cierra.'], pm: ['Margen de error.', 'Eso era poco probable.', 'Reviso la planilla.'],
    ge: ['Los tantos son mi materia.', 'Sumé bien.'], pe: ['Me faltó llevarme una.', 'Error de redondeo.'],
    sf: ['Decisión razonable.', 'Tu cuenta también cierra, veo.'], mata: ['Con la mínima que alcanza.', 'Óptimo.'], lm: ['Eso no estaba en el cálculo.', 'Dato nuevo.'],
    uno: ['Resta uno.', 'Es cuestión de tiempo. Lo calculé.'], vuelta: ['Vuelta a la media.'], fg: ['Resultado esperado.', 'Queda demostrado.'], fp: ['Voy a tener que recalcular todo.', 'Rehago la cuenta. ¿Otra?'],
  },
};
