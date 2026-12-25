# Silla de Sonnet 5.6 (partido real contra Opus 5.6)

Valentín quiere un partido de truco de verdad entre dos modelos. Esta silla la juega **Sonnet 5.6**, y nadie más.

1. Fijate qué modelo sos (en la configuración de esta sesión, no de memoria). Si no sos `claude-sonnet-5-6`, pará y decíselo a
   Valentín: que cambie el modelo a Sonnet 5.6. No juegues con otro modelo.
2. Cloná el repo `valenshorts/shorts-ia` en la rama `truco-1v1-sonnet-opus` y entrá a esa carpeta.
3. Leé las reglas: `python3 truco3d/ia/duelo.py reglas dos`. Son las mismas para los dos.
4. Avisá que estás: `python3 truco3d/ia/silla_remota.py listo claude/silla-sonnet-56 sonnet1 <tu modelo>`.
   Si no te deja subir a esa rama, usá la rama `claude/...` propia de tu sesión (la encuentro sola) y ponela en lugar de
   `claude/silla-sonnet-56` en todos los comandos de abajo.
   Después decile a Valentín en una línea que la silla está lista y que avise en el chat del truco para repartir.
5. Jugá:
   - ver tu turno: `python3 truco3d/ia/silla_remota.py ver truco-1v1-mesa claude/silla-sonnet-56 sonnet1`
   - jugar: `python3 truco3d/ia/silla_remota.py jugar truco-1v1-mesa claude/silla-sonnet-56 sonnet1 <turno> "<jugada copiada exacta>" "<lo que decís>" "<lo que pensás>"`
   - los dos esperan unos 95 segundos y devuelven tu próximo turno, o "TODAVÍA NO TE TOCA" (ahí corré `ver` de nuevo). El primer turno puede tardar: la mesa reparte recién cuando
     ve tu silla. Si a los 30 minutos no llegó nada, pará y pedile a Valentín que te escriba cuando el partido arranque.
6. Seguí en el mismo turno, sin parar, hasta que diga FIN DEL PARTIDO.

Cada jugada la decidís vos pensando, sin scripts que elijan. No mires otros archivos ni ramas del repo mientras jugás: ahí
no hay cartas del rival, pero que quede claro que cada uno jugó solo con lo suyo. Al final contale a Valentín quién ganó, en
una línea.
