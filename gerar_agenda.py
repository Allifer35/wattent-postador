"""Reescreve a agenda.csv com os 24 videos de cada conta, de 20 em 20 minutos.

Uso: python gerar_agenda.py "AAAA-MM-DD HH:MM" ids.json
  - horario de Brasilia do 1o post
  - ids.json: {"BR/BR-01.mp4": "<id no Google Drive>", ...}
Os 3 perfis postam em paralelo; os tipos se alternam: barbearia, clinica, salao.
Linhas antigas da agenda sao mantidas.
"""
import csv
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
CONTAS = {"BR": "wattentia_br", "ES": "wattentia_es", "EN": "wattentia"}
INTERVALO = timedelta(minutes=20)
CAMPOS = ["quando", "conta", "video", "legenda", "drive"]

inicio = datetime.strptime(sys.argv[1], "%Y-%m-%d %H:%M")
ids = json.loads(Path(sys.argv[2]).read_text())

ordem = []  # 01,09,17,02,10,18,...
for k in range(8):
    ordem += [(1 + k, "barbearia"), (9 + k, "clinica"), (17 + k, "salao")]

agenda = RAIZ / "agenda.csv"
with agenda.open(encoding="utf-8", newline="") as f:
    antigas = [r for r in csv.DictReader(f)]

novas = []
for lang, conta in CONTAS.items():
    for pos, (num, tipo) in enumerate(ordem):
        quando = inicio + pos * INTERVALO
        novas.append({
            "quando": quando.strftime("%Y-%m-%d %H:%M"),
            "conta": conta,
            "video": f"{lang}-{num:02d}-{tipo}.mp4",
            "legenda": f"{lang}-{tipo}-{(num - 1) % 3 + 1}.txt",
            "drive": ids[f"{lang}/{lang}-{num:02d}.mp4"],
        })
novas.sort(key=lambda r: (r["quando"], r["conta"]))

with agenda.open("w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=CAMPOS, lineterminator="\n", restval="")
    w.writeheader()
    w.writerows(antigas + novas)
print(f"{len(novas)} posts agendados: de {novas[0]['quando']} ate {novas[-1]['quando']}")
