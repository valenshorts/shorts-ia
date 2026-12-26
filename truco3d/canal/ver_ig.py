"""Solo lee el perfil de Instagram de Proyecto Truco (biografía, link y seguidores). No renueva ni cambia nada."""
import os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from instagram import API, ENC, _ssl, http
tok = _ssl(['-d'], ENC.read_text().strip() + '\n') if ENC.exists() else os.environ['IG_TOKEN_TRUCO'].strip()
print(f'::add-mask::{tok}')
for campos in ('username,name,biography,website,followers_count,media_count,account_type', 'username,followers_count,media_count,account_type'):
    try:
        print('IG:', http(f'{API}/me?fields={campos}&access_token={tok}')); break
    except Exception as e:
        print('IG error:', str(e).replace(tok, '***')[:200])
