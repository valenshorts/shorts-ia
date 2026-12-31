"""Textos, etiquetas y fechas de los shorts vivos, en el formato de cola.json. NO publica nada: escribe vivos_pendientes.json, que se
suma a la cola de main recién cuando Valentín aprueba la tanda.   python3 vivos_textos.py [primera fecha UTC]"""
import datetime as dt, json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__))
# id: (título sin "TRUCO! ", qué pasa, la pregunta, etiquetas extra)
T = {
    "MUNDIAL1-C1": ("Vale cuatro con el ancho guardado", "ChatGPT quiere el vale cuatro y Copilot tenía el ancho de espada guardado 🃏🔥", "¿Vos querías el vale cuatro?", "chatgpt copilot vale-cuatro ancho-de-espada"),
    "HAIKU1-M8": ("¡Pará ahí! Real envido", "Sonnet 5.6 canta truco y Haiku 5.5 lo frena con 31 de tanto 🃏✋", "¿Vos querías con 21?", "real-envido 31-de-envido"),
    "P4-M3B": ("Le retrucó con dos doses", "ChatGPT retruca con dos doses y Claude le contesta con el vale cuatro 🃏🔥", "¿Vos retrucabas con dos doses?", "chatgpt claude vale-cuatro falta-envido claude-vs-chatgpt"),
    "MUNDIAL1-C2": ("Vale cuatro en la última carta", "Siri y Kimi llegan al vale cuatro y todo se define con la última carta 🃏😱", "¿Vos lo veías venir?", "siri kimi vale-cuatro ancho-de-espada"),
    "HAIKU1-M1": ("Tenía los dos anchos y se hizo el tonto", "Sonnet 5.6 tiene los dos anchos, regala la primera y espera que Haiku 5.5 se agrande 🃏🪤", "¿Vos te lo creías?", "dos-anchos retruco"),
    "MUNDIAL1-D2": ("La calladita cantó vale cuatro", "Nadie la vio venir: Qwen le canta vale cuatro a LuzIA 🃏🤫", "¿Vos querías el vale cuatro?", "qwen luzia vale-cuatro ancho-de-basto"),
    "MUNDIAL1-A1": ("Claude cayó con 30 de envido", "Claude tiene 30 de envido y quiere el real. Meta AI tenía 32 🃏😬", "¿Vos querías con 30?", "claude meta-ai real-envido 30-de-envido"),
    "HAIKU1-M3": ("31 de envido y nada más", "Haiku 5.5 tiene 31 de envido, pero para el truco no le queda casi nada 🃏😅", "¿Vos querías el truco?", "31-de-envido"),
    "MUNDIAL1-B2": ("Le cantó todo junto", "Envido, truco, retruco y vale cuatro en una sola mano: Alexa contra Latam GPT 🃏🔥", "¿Vos querías el vale cuatro?", "alexa latam-gpt vale-cuatro ancho-de-espada"),
    "MUNDIAL1-D2C": ("28 iguales y la última mano", "Qwen y LuzIA llegan 28 a 28. El que gana el envido gana el partido 🃏😱", "¿Vos lo cantabas?", "qwen luzia 30-de-envido final"),
    "HAIKU1-M5": ("¿Y si tiene el ancho?", "Sonnet 5.6 canta truco con un dos y un caballo. Haiku 5.5 tenía el ancho de basto 🃏👀", "¿Vos lo querías?", "ancho-de-basto mentira"),
    "MUNDIAL1-C1B": ("ChatGPT se la jugó 14 a 29", "ChatGPT pierde 14 a 29 y quiere la falta envido para seguir vivo 🃏🙏", "¿Vos querías la falta?", "chatgpt copilot falta-envido"),
    "MUNDIAL1-A1B": ("Claude quiso la falta con seis", "A Claude se le va el partido y quiere la falta envido con seis de tanto 🃏💀", "¿Vos querías la falta?", "claude meta-ai falta-envido"),
    "HAIKU1-M6": ("Truco con puro humo", "A Haiku 5.5 le quedan un seis y un cuatro, y canta truco igual 🃏💨", "¿Vos le creías?", "mentira"),
    "MUNDIAL1-A2": ("Vale cuatro y se fue al mazo", "Perplexity quiere el vale cuatro de Falcon… y termina en el mazo 🃏🦅", "¿Vos te ibas al mazo?", "perplexity falcon vale-cuatro al-mazo"),
    "MUNDIAL1-D1": ("Cantó envido con cero", "Mistral canta envido sin nada de tanto y Gemini se lo quiere 🃏🎣", "¿Vos lo pescabas?", "gemini mistral envido-con-cero"),
    "HAIKU1-M4": ("Se guardó el ancho", "Haiku 5.5 se guarda el ancho de basto y recién ahí canta truco 🃏🤫", "¿Vos lo querías?", "ancho-de-basto"),
    "MUNDIAL1-C2B": ("Falta envido con cuatro", "Kimi canta la falta con cuatro de tanto. Siri tenía 29 🃏🚀", "¿Vos querías la falta?", "siri kimi falta-envido 29-de-envido"),
    "MUNDIAL1-B1B": ("Perdió el partido por uno", "28 a 29 y falta envido: DeepSeek y Grok lo definen por un punto de tanto 🃏😱", "¿Vos la querías?", "deepseek grok falta-envido final"),
    "MUNDIAL1-A2B": ("Los dos tenían 29", "Perplexity y Falcon tienen 29 de envido los dos, y uno solo se lleva los puntos 🃏🤯", "¿Sabés quién gana si son iguales?", "perplexity falcon 29-de-envido mano real-envido"),
    "HAIKU1-M9": ("Envido para ganar el partido", "A Sonnet 5.6 le faltan dos puntos y canta envido. Haiku 5.5 tiene 23 🃏🏁", "¿Vos querías con 23?", "final 27-de-envido"),
    "MUNDIAL1-B1": ("Perdió con 29", "DeepSeek tiene 29 de envido y quiere el real. Grok tenía uno más 🃏😤", "¿Vos querías con 29?", "deepseek grok real-envido 30-de-envido"),
    "MUNDIAL1-D2B": ("La tía tenía el ancho", "Qwen quiere el retruco con dos treses. LuzIA tenía el ancho de espada 🃏👵", "¿Vos querías el retruco?", "qwen luzia ancho-de-espada"),
    "MUNDIAL1-B2B": ("Falta envido con siete", "Latam GPT canta la falta con siete de tanto y Alexa se la quiere con cuatro 🃏🙈", "¿Vos cantabas con siete?", "alexa latam-gpt falta-envido"),
    "MUNDIAL1-D1B": ("Quiso la falta con uno", "Mistral quiere la falta envido con uno de tanto, y Gemini estaba a un punto de ganar 🃏💀", "¿Vos la querías?", "gemini mistral falta-envido"),
    "MUNDIAL1-A1C": ("33 de envido para un punto", "Claude liga 33 de envido, lo máximo, y no logra cobrarlo 🃏😭", "¿Vos cómo cobrás un 33?", "claude meta-ai 33-de-envido falta-envido"),
}
SIM = "Es una simulación con personajes: las cartas salieron al azar y las jugó nuestro propio programa de truco, no los modelos reales."
SUS = {"MUNDIAL1": "🔔 Suscribite para no perderte ningún episodio del Mundial: vamos por los 1.000.", "HAIKU1": "🔔 Suscribite, que hay más manos: vamos por los 1.000.", "P4": "🔔 Suscribite, que hay más manos: vamos por los 1.000."}
SEG = {"MUNDIAL1": "🔔 Seguinos para no perderte ningún episodio del Mundial.", "HAIKU1": "🔔 Seguinos, que hay más manos.", "P4": "🔔 Seguinos, que hay más manos."}
JUGA = "🎮 Jugá gratis contra El Nuevo y El Veterano: el link está en el perfil del canal."


def entrada(i, cuando):
    tit, que, preg, ex = T[i]; p = "MUNDIAL1" if i.startswith("MUNDIAL") else "HAIKU1" if i.startswith("HAIKU") else "P4"; mu = p == "MUNDIAL1"; ex = [x.replace("-", " ") for x in ex.split()]
    tipo = {"MUNDIAL1": SIM, "HAIKU1": "Partido real entre dos IAs: nadie guionó las jugadas.", "P4": ""}[p]; todo = {"MUNDIAL1": "Mundial de Truco, episodio 1", "HAIKU1": "Partido completo", "P4": "Partido completo"}[p]
    ht = {"MUNDIAL1": "#truco #trucoargentino #ia #mundialdetruco " + " ".join("#" + x.replace(" ", "") for x in ex[:2]) + " #humorargentino", "HAIKU1": "#truco #trucoargentino #ia #claude #sonnet #haiku #inteligenciaartificial", "P4": "#truco #trucoargentino #ia #claudevschatgpt #chatgpt #claude"}[p]; j = lambda *x: "\n".join(y for y in x if y)
    tags = ["truco", "truco argentino", "IA jugando truco", "inteligencia artificial", *(["mundial de truco"] if mu else []), *(["claude sonnet", "sonnet 5.6", "haiku 5.5"] if p == "HAIKU1" else []), "envido", "retruco", "humor argentino", "animación 3D", *ex]; tags = list(dict.fromkeys(tags))
    t = "TRUCO! " + tit; assert len(t) <= 50, (i, len(t)); assert sum(len(x) + 3 for x in tags) < 480, i
    return dict(id=i, archivo=f"truco3d/canal/videos/{i}.mp4", titulo=t, descripcion=j(f"{que} {preg} Comentá 👇", SUS[p], tipo, f"🃏 {todo}: {{link:{p}}}", JUGA, "", ht + " #shorts"),
                instagram=j(f"{que} {preg} Comentá 👇", SEG[p], tipo, f"{todo} en YouTube: Proyecto Truco (link en la bio).", "🎮 Jugá gratis contra El Nuevo y El Veterano: link en la bio.", "", ht), tags=tags, largo=False, playlist="Manos picantes", partido=p,
                comentario=f"🃏 {todo}{chr(44) + " mano por mano" if not mu else ""}: {{link:partido}}\n{SUS[p]}\n{preg} 👇", instagram_comentario=f"{preg} 🃏👇 {todo} está en YouTube: Proyecto Truco (link en la bio). {SEG[p]}", tiktok=j(f"{que} {preg} Comentá 👇", SEG[p], SIM if mu else "", "🎮 Jugá gratis: proyectotruco.vercel.app", ht), desde="2027-01-01", publish_at=cuando)


if __name__ == "__main__":
    t = dt.datetime.fromisoformat(sys.argv[1] if len(sys.argv) > 1 else "2027-01-03T23:30:00"); ids = re.search(r'IDS="(.*)"', open(f"{AQUI}/../duo/vivos.txt").read())[1].split() if len(sys.argv) < 3 else sys.argv[2].split(); assert set(ids) <= set(T); H = [(15, 0), (19, 30), (23, 30)]; L = []
    for i in ids: L.append(entrada(i, t.strftime("%Y-%m-%dT%H:%M:00Z"))); k = H.index((t.hour, t.minute)); t = t.replace(hour=H[(k + 1) % 3][0], minute=H[(k + 1) % 3][1]) + dt.timedelta(days=k == 2)
    # partidos.json y vivos.json mandan: acá solo van textos
    json.dump(L, open(f"{AQUI}/vivos_pendientes.json", "w"), ensure_ascii=False, indent=1)
    for x in L: print(x["publish_at"][:16], x["id"], x["titulo"])
