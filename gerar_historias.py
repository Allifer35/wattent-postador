"""Gera legendas + agenda para os 72 videos de 'Videos Historias' (Barbearia/Salao/Clinica).

Uso: python gerar_historias.py "2026-12-03 08:00" [minutos_entre_posts]
- Texto de cada legenda vem de 'Videos Historias/Legendas Instagram.md'
- Acrescenta localizacao (📍) e hashtags de publico amplo (mulheres/homens)
- Um post a cada N min (padrao 20) por perfil, os 3 perfis em paralelo, nichos intercalados
"""
import csv
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
PASTA = RAIZ / "Videos Historias"
SAIDA = RAIZ / "legendas" / "historias"
CONTA = {"PT": "wattentia_br", "EN": "wattentia", "ES": "wattentia_es"}
LOCAL = {"PT": "📍 Brasil", "EN": "📍 United States", "ES": "📍 España"}
TAGS = {
    ("PT", "Barbearia"): "#barbearia #barba #homens #cabelomasculino #WattentIA",
    ("PT", "Salao"): "#salaodebeleza #beleza #mulheres #autoestima #WattentIA",
    ("PT", "Clinica"): "#clinicadeestetica #estetica #mulheres #autocuidado #WattentIA",
    ("EN", "Barbearia"): "#barbershop #beard #men #menshair #WattentIA",
    ("EN", "Salao"): "#hairsalon #beauty #women #selfcare #WattentIA",
    ("EN", "Clinica"): "#medspa #skincare #women #selfcare #WattentIA",
    ("ES", "Barbearia"): "#barberia #barba #hombres #cortedepelo #WattentIA",
    ("ES", "Salao"): "#salondebelleza #belleza #mujeres #autoestima #WattentIA",
    ("ES", "Clinica"): "#clinicaestetica #estetica #mujeres #autocuidado #WattentIA",
}


def ler_legendas() -> dict:
    md = (PASTA / "Legendas Instagram.md").read_text(encoding="utf-8")
    out = {}
    for bloco in re.split(r"^## @\S+ – ", md, flags=re.M)[1:]:
        arq, _, corpo = bloco.partition("\n")
        corpo = re.split(r"^---\s*$|^# ", corpo, flags=re.M)[0]
        linhas = [l for l in corpo.strip().splitlines() if not l.strip().startswith("#")]
        out[arq.strip()] = "\n".join(linhas).strip()
    return out


def main() -> None:
    inicio = datetime.strptime(sys.argv[1], "%Y-%m-%d %H:%M")
    passo = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    textos = ler_legendas()
    SAIDA.mkdir(parents=True, exist_ok=True)
    linhas = []
    for lang in ("PT", "EN", "ES"):
        nichos = {n: sorted((PASTA / n / lang).glob("*.mp4")) for n in ("Barbearia", "Salao", "Clinica")}
        ordem = [(n, nichos[n][i]) for i in range(8) for n in ("Barbearia", "Salao", "Clinica")]
        for k, (nicho, video) in enumerate(ordem):
            texto = textos[video.name]  # KeyError = video sem legenda no .md
            leg = SAIDA / (video.stem + ".txt")
            leg.write_text(f"{texto}\n\n{LOCAL[lang]}\n\n{TAGS[(lang, nicho)]}\n", encoding="utf-8")
            quando = inicio + timedelta(minutes=passo * k)
            linhas.append([quando.strftime("%Y-%m-%d %H:%M"), CONTA[lang], video.name,
                           f"historias/{leg.name}", ""])
    linhas.sort()
    with (RAIZ / "agenda.csv").open(encoding="utf-8", newline="") as f:
        antigas = [r for r in csv.reader(f) if not (len(r) > 3 and r[3].startswith("historias/"))]
    with (RAIZ / "agenda.csv").open("w", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(antigas + linhas)
    with (RAIZ / "ordem_upload.txt").open("w", encoding="utf-8") as f:
        for q, c, v, _, _ in linhas:
            lang = {"wattentia_br": "PT", "wattentia": "EN", "wattentia_es": "ES"}[c]
            nicho = v.split("-")[2]
            f.write(f"{PASTA / nicho / lang / v}\n")
    print(len(linhas), "posts agendados de", linhas[0][0], "ate", linhas[-1][0])


if __name__ == "__main__":
    main()
