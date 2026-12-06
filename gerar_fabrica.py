"""Legendas + agenda do 'Lote Fabrica' (72 videos: Barbearia/Salao/Clinica x PT/EN/ES).

Uso: python -X utf8 gerar_fabrica.py "2026-12-06 13:20" 20
- 1a linha: o gancho da historia de cada personagem (legendas/historias no git)
- texto novo (3 variacoes por idioma), CTA, 📍 pais e hashtag do pais
"""
import csv
import shutil
import sys
from datetime import datetime, timedelta
from pathlib import Path

import subprocess

RAIZ = Path(__file__).resolve().parent
LOTE = RAIZ / "Lote Fabrica"
ENVIO = RAIZ / "Videos Historias" / "_envio_fabrica"
SAIDA = RAIZ / "legendas" / "fabrica"
PREFIXO = "Fabrica-"
CONTA = {"PT": "wattentia_br", "EN": "wattentia", "ES": "wattentia_es"}
LOCAL = {"PT": "📍 Brasil", "EN": "📍 United States", "ES": "📍 España"}
CTA = {
    "PT": "👉 Chama a gente no direct ou acesse site.wattentia.org",
    "EN": "👉 Send us a DM or visit site.wattentia.org",
    "ES": "👉 Escríbenos por DM o visita site.wattentia.org",
}
CORPO = {
    "PT": [
        "Enquanto você cuida de quem está na sua frente, a Wattent IA responde no WhatsApp na hora, entende áudio e já marca na agenda.",
        "Nenhuma mensagem sem resposta, nenhum horário perdido. A Wattent IA atende seus clientes no WhatsApp 24h e agenda sozinha.",
        "Sem mensalidade e sem taxa de instalação: você só paga 12% do que a Wattent IA agendar ou vender pra você. Ela responde no WhatsApp na hora e enche sua agenda.",
    ],
    "EN": [
        "While you take care of the person in front of you, Wattent IA answers on WhatsApp instantly, understands voice notes and books straight into your calendar.",
        "No unanswered message, no lost booking. Wattent IA handles your clients on WhatsApp 24/7 and books them on its own.",
        "No monthly fee, no setup fee: you only pay 12% of what Wattent IA books or sells for you. It answers on WhatsApp instantly and fills your calendar.",
    ],
    "ES": [
        "Mientras atiendes a quien tienes delante, Wattent IA responde por WhatsApp al instante, entiende audios y agenda directo en tu calendario.",
        "Ningún mensaje sin respuesta, ninguna cita perdida. Wattent IA atiende a tus clientes por WhatsApp 24/7 y agenda sola.",
        "Sin cuota mensual ni coste de instalación: solo pagas un 12% de lo que Wattent IA agenda o vende por ti. Responde por WhatsApp al instante y llena tu agenda.",
    ],
}
TAGS = {
    ("PT", "Barbearia"): "#barbearia #barbeiro #homens #empreendedor #brasil",
    ("PT", "Salao"): "#salaodebeleza #cabeleireira #mulheres #autoestima #brasil",
    ("PT", "Clinica"): "#clinicadeestetica #estetica #mulheres #autocuidado #brasil",
    ("EN", "Barbearia"): "#barbershop #barber #men #smallbusiness #usa",
    ("EN", "Salao"): "#hairsalon #hairstylist #women #selfcare #usa",
    ("EN", "Clinica"): "#medspa #skincare #women #selfcare #usa",
    ("ES", "Barbearia"): "#barberia #barbero #hombres #emprendedores #españa",
    ("ES", "Salao"): "#peluqueria #peluquera #mujeres #autoestima #españa",
    ("ES", "Clinica"): "#clinicaestetica #estetica #mujeres #autocuidado #españa",
}


def gancho(video: str) -> str:
    txt = subprocess.run(["git", "show", f"HEAD:legendas/historias/{Path(video).stem}.txt"],
                         cwd=RAIZ, capture_output=True, check=True).stdout.decode("utf-8")
    return txt.strip().splitlines()[0].strip()


def main() -> None:
    inicio = datetime.strptime(sys.argv[1], "%Y-%m-%d %H:%M")
    passo = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    SAIDA.mkdir(parents=True, exist_ok=True)
    ENVIO.mkdir(parents=True, exist_ok=True)
    linhas = []
    for lang in ("PT", "EN", "ES"):
        nichos = {n: sorted((LOTE / n / lang).glob("*.mp4")) for n in ("Barbearia", "Salao", "Clinica")}
        ordem = [(n, nichos[n][i]) for i in range(8) for n in ("Barbearia", "Salao", "Clinica")]
        for k, (nicho, video) in enumerate(ordem):
            leg = SAIDA / (video.stem + ".txt")
            leg.write_text(
                f"{gancho(video.name)}\n\n{CORPO[lang][k % 3]}\n\n{CTA[lang]}\n\n{LOCAL[lang]}\n\n{TAGS[(lang, nicho)]}\n",
                encoding="utf-8")
            copia = ENVIO / (PREFIXO + video.name)
            if not copia.exists():
                shutil.copy2(video, copia)
            quando = inicio + timedelta(minutes=passo * k)
            linhas.append([quando.strftime("%Y-%m-%d %H:%M"), CONTA[lang], copia.name, f"fabrica/{leg.name}", ""])
    linhas.sort()
    with (RAIZ / "agenda.csv").open("a", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(linhas)
    with (RAIZ / "ordem_upload_fabrica.txt").open("w", encoding="utf-8") as f:
        f.writelines(f"{ENVIO / v}\n" for _, _, v, _, _ in linhas)
    print(len(linhas), "posts de", linhas[0][0], "ate", linhas[-1][0])


if __name__ == "__main__":
    main()
