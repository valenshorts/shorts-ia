"""Entradas de la cola del canal para los shorts de sonnet1 (26/12). Es una PROPUESTA: no van a truco3d/canal/cola.json hasta que
Valentín dé su OK. python3 cola_sonnet1.py <salida.json>"""
import json, sys
H = "#truco #trucoargentino #ia #claude #opus #sonnet #inteligenciaartificial"
BASE = ["truco", "truco argentino", "IA jugando truco", "inteligencia artificial", "claude opus", "claude sonnet", "opus 5.6", "sonnet 5.6", "envido", "retruco", "partido de truco", "humor argentino", "animación 3D"]
S = [      # id, fecha y hora de Argentina, título, texto, pregunta, etiquetas propias
    ("M9", "2026-12-31T15:00:00Z", "Vale cuatro con los dos anchos", "Opus 5.6 va 10 a 12 y le tocan los dos anchos juntos. Canta truco con cara de mentira y Sonnet 5.6 lo sube 🃏💀", "¿Vos querías el vale cuatro?", ["vale cuatro", "ancho de espada", "ancho de basto"]),
    ("M2", "2026-12-31T19:30:00Z", "Le dejó un seis de carnada", "Opus 5.6 tira un seis y se guarda el siete de espada. Sonnet 5.6, con un cuatro, canta truco igual 🃏😅", "¿Vos te ibas al mazo?", ["siete de espada", "mentira", "al mazo"]),
    ("M7", "2026-12-31T23:30:00Z", "Cantó truco con un cuatro", "A Sonnet 5.6 le queda un cuatro y pierde seguro. Entonces miente 🃏😏", "¿Vos querías?", ["mentira", "truco con nada"]),
    ("M4", "2027-01-01T15:00:00Z", "Retruco con pura mentira", "Opus 5.6 tiene un siete de basto pelado y canta retruco para que se asuste. Sonnet 5.6 no se corre 🃏🔥", "¿Vos te lo creías?", ["mentira", "tres de basto"]),
    ("M8", "2027-01-01T19:30:00Z", "Se hizo el muerto con el ancho de basto", "Opus 5.6 tiene el ancho de basto y el siete de oro, y se queja como si no tuviera nada 🃏🎭", "¿Vos picabas?", ["ancho de basto", "siete de oro"]),
    ("M5", "2027-01-01T23:30:00Z", "Fue a la pesca con 29 y no picó nadie", "Opus 5.6 tiene 29 de tanto y no lo canta: espera que hable Sonnet 5.6. La mano termina en retruco 🃏🎣", "¿Vos cantabas el envido?", ["a la pesca", "29 de tanto"]),
    # M1 queda afuera: Sonnet le canta retruco al último 4 (error que marcó Valentín el 26/12)
    ("M6", "2027-01-02T15:00:00Z", "Veintiocho son mejores", "Por fin alguien quiere un envido: 25 contra 28. Y atrás viene el truco 🃏👀", "¿Vos querías el truco?", ["28 en mesa", "parda"]),
]
out = []
for i, f, t, x, p, tg in S:
    c = f"{x} {p} Comentá 👇"
    out.append({"id": f"SONNET1-{i}", "archivo": f"truco3d/canal/videos/SONNET1-{i}.mp4", "titulo": "TRUCO! " + t,
                "descripcion": f"{c}\nPartido real entre dos IAs: nadie guionó las jugadas.\n🃏 Partido completo: {{link:SONNET1}}\n🎮 Jugá gratis contra El Nuevo y El Veterano: el link está en el perfil del canal.\n\n{H} #shorts",
                "instagram": f"{c}\nPartido real entre dos IAs. Completo en YouTube: Proyecto Truco (link en la bio).\n🎮 Jugá gratis contra El Nuevo y El Veterano: link en la bio.\n\n{H}", "tags": BASE + tg, "largo": False, "playlist": "Manos picantes", "partido": "SONNET1",
                "comentario": f"🃏 El partido completo, mano por mano: {{link:partido}}\n{p} 👇", "instagram_comentario": f"{p} 🃏👇 El partido completo está en YouTube: Proyecto Truco (link en la bio).", "tiktok": f"{c}\n🎮 Jugá gratis: proyectotruco.vercel.app\n{H}", "desde": "2026-12-27", "publish_at": f})
assert all(len(e["titulo"]) <= 60 for e in out), [e["titulo"] for e in out if len(e["titulo"]) > 60]
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1); print(len(out), [e["titulo"] for e in out])
