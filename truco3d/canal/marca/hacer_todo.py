"""Genera todo el paquete visual del canal en una carpeta.
Uso: python3 truco3d/canal/marca/hacer_todo.py <salida>
  <salida>/perfil      fotos de perfil 800x800 + lámina de cómo se ven
  <salida>/banner      banners 2560x1440 + guía de zona segura + vista celular
  <salida>/miniaturas  miniaturas 1280x720, portadas 1080x1920, pantalla final, marcas de agua
Para otro nombre de canal: cambiar NOMBRE en marca.py, p. ej. ("IA", "TRUQUERA")."""
import os, sys, subprocess
AQUI = os.path.dirname(os.path.abspath(__file__))
out = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "marca_salida")
R = os.path.join(AQUI, "renders")
for sub in ("perfil", "banner", "miniaturas"):
    os.makedirs(os.path.join(out, sub), exist_ok=True)
py = sys.executable
subprocess.run([py, os.path.join(AQUI, "perfiles.py"), os.path.join(out, "perfil")], check=True)
subprocess.run([py, os.path.join(AQUI, "banners.py"), os.path.join(out, "banner"), os.path.join(R, "wide.jpg")], check=True)
subprocess.run([py, os.path.join(AQUI, "miniaturas.py"), os.path.join(out, "miniaturas"), R], check=True)
print("OK", out)
