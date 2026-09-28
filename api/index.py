import os
import sys

# Garante que os módulos da raiz do projeto (main.py, database.py)
# sejam importáveis quando a função roda sob /api na Vercel.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app  # noqa: E402

# A Vercel (runtime Python) detecta a variável `app` (ASGI) e a serve.
