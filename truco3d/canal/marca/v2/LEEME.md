# Marca v2 (26/12): foto de perfil y banner

- `piezas.py`: cartas, cabeza, guantes, espada, basto, moneda, letras, luces (Blender 5.1: `pip install bpy==5.1.2`).
- `python3 perfil.py guino|anchos salida.png 1600 128` (2 a 6 min) y `python3 banner.py mesa|anchos salida.png 2560 96` (2 a 8 min, 4 núcleos).
- `python3 armar.py <renders> <salida>`: resplandor, archivos finales y lámina de cómo se ven. Los renders se llaman `perfil_<modo>.png` y `banner_<modo>.png`.
- Banner: lo importante va en la franja del medio (1546x423 de 2560x1440). Es lo único que se ve en el celu.
- Guiñar un ojo es la seña del ancho de basto: por eso el personaje lo tiene en la mano.
- Cartas: Basquetteur, CC BY-SA 3.0 (crédito en la descripción del canal). La espada y el basto 3D son modelos propios.
