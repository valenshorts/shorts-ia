// "Jugale a la IA": primera versión pública del sitio (22/12).
// Solo práctica contra los dos personajes del canal (El Nuevo y El Veterano), gratis, sin cuenta y sin monedas.
// Quien juega es el cerebro del sitio (motor.js) con la personalidad de cada uno, NO el modelo de IA en vivo:
// los textos lo dicen así a propósito. Se carga antes de app.js; las funciones se usan recién cuando corre el router.
window.MODO_IA = true;

// Dónde se guardan los mails de "Avisame cuando salga el online". Con null no se guarda NADA (el formulario avisa
// que es una prueba). Los mails caen en las respuestas del formulario.
window.LISTA_ESPERA = { // Formulario de Google "Proyecto Truco: avisame cuando salga el online" (cuenta de Valentín, 22/12)
  url: 'https://docs.google.com/forms/d/e/1FAIpQLSeLsLiAuqgpJOUxQB9HfmnupR5WA4i2hye6SHm3KsFonoKYRw/formResponse',
  campo: 'entry.1013346924',
};

const IA = {
  rivales: ['nuevo', 'veterano'],
  rutaOk(r, arg) {
    if (!r || r === 'aprender' || r === 'avisame') return true;
    return r === 'mesa' && arg === 'bot';
  },
  rutas: {
    '': (...a) => IA.portada(...a),
    mesa: (a, s) => rutas.mesa(a, s),
    aprender: (a, s) => rutas.aprender(a, s),
    avisame: () => { IA.portada(); setTimeout(() => { const f = $('#avisame'); if (f) { f.scrollIntoView({ behavior: 'smooth', block: 'center' }); $('input', f).focus(); } }, 50); },
  },

  portada() {
    let meta = E.iaMeta || 15, flor = !!E.practicaFlor;
    const reg = k => { const r = (E.ia || {})[k]; return r && r.pj ? `Le ganaste ${r.pg} de ${r.pj}` : 'Todavía no le jugaste'; };
    app.innerHTML = `
    <section class="ia-hero">
      <div class="ia-caras">${IA.rivales.map(k => `<img src="${PERSONAJES[k].foto}" alt="${PERSONAJES[k].nombre}">`).join('<span class="ia-vs">VS</span>')}</div>
      <h1 class="ia-titulo">Jugale a la IA</h1>
      <p class="ia-sub">Truco argentino contra los personajes de <b>Proyecto Truco</b>. Gratis, sin registrarte y sin monedas.</p>
    </section>
    <div class="ia-opciones">
      <div class="segmento" id="pts"><button data-v="15" class="${meta === 15 ? 'activo' : ''}">A 15</button><button data-v="30" class="${meta === 30 ? 'activo' : ''}">A 30</button></div>
      <div class="segmento" id="flor"><button data-v="no" class="${flor ? '' : 'activo'}">Sin flor</button><button data-v="si" class="${flor ? 'activo' : ''}">🌸 Con flor</button></div>
    </div>
    <div class="ia-rivales">${IA.rivales.map(k => { const p = PERSONAJES[k]; return `
      <button class="ia-rival" data-rival="${k}" style="--c:${p.color}">
        <img src="${p.foto}" alt="">
        <div class="ia-rival-txt"><b>${p.nombre}</b><span>${p.frase}</span><small>${reg(k)}</small></div>
        <span class="btn amarillo">Jugar</span>
      </button>`; }).join('')}
    </div>
    <details class="ia-aclara"><summary>¿Es una IA de verdad?</summary>
      <p>El Nuevo y El Veterano son los personajes de los videos del canal. Acá no juega el modelo de IA en vivo: juega la máquina de este sitio, armada para jugar como cada uno (El Nuevo se manda y miente más; El Veterano juega seguro). Tus partidas no salen de tu teléfono.</p>
    </details>
    <section class="ia-espera" id="avisame">
      <span class="chip violeta">PRÓXIMAMENTE</span>
      <h2>Online contra gente de verdad</h2>
      <p class="gris">Mesas con amigos por código y torneos del canal. Dejá tu mail y te avisamos cuando salga. Nada más que eso: un solo mail.</p>
      <form id="formEspera" class="ia-form" novalidate>
        <input type="email" name="email" placeholder="tu@mail.com" autocomplete="email" required aria-label="Tu mail">
        <button class="btn amarillo" type="submit">Avisame</button>
      </form>
      <p class="chico gris" id="esperaMsg">${window.LISTA_ESPERA ? 'Usamos tu mail solo para este aviso. Te podés borrar cuando quieras.' : 'Versión de prueba: todavía no guardamos ningún mail.'}</p>
    </section>
    ${pie()}`;
    const seg = (id, f) => $(id).onclick = e => { const b = e.target.closest('button'); if (!b) return; f(b.dataset.v); $(id).querySelectorAll('button').forEach(x => x.classList.toggle('activo', x === b)); };
    seg('#pts', v => { meta = +v; E.iaMeta = meta; guardar(); });
    seg('#flor', v => { flor = v === 'si'; E.practicaFlor = flor; guardar(); });
    app.querySelectorAll('[data-rival]').forEach(b => b.onclick = () => { location.hash = `#/mesa/bot/${b.dataset.rival}/${meta}${flor ? '/flor' : ''}`; });
    $('#formEspera').onsubmit = e => { e.preventDefault(); IA.anotar(e.target.email.value.trim()); };
  },

  async anotar(mail) {
    const msg = $('#esperaMsg');
    if (!/^[^@\s]+@[^@\s]+\.[a-z]{2,}$/i.test(mail)) { msg.textContent = 'Revisá el mail, parece que le falta algo.'; return; }
    if (!window.LISTA_ESPERA) { msg.textContent = 'Gracias. Esto todavía es una prueba: tu mail NO se guardó.'; return; }
    try {
      // Google Forms: se manda al formulario y la respuesta cae en su planilla (no se puede leer la respuesta: no-cors).
      const { url, campo } = window.LISTA_ESPERA, fd = new FormData(); fd.append(campo, mail);
      await fetch(url, { method: 'POST', mode: 'no-cors', body: fd, credentials: 'omit' });
      E.anotadoEspera = true; guardar();
      msg.textContent = '¡Listo! Te avisamos cuando salga el online.';
    } catch { msg.textContent = 'No se pudo anotar. Probá de nuevo en un rato.'; }
  },
};
