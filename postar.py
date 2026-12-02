"""Postador automatico de Reels (Wattent IA).

Roda no GitHub Actions a cada 15 minutos. Le agenda.csv, e para cada linha
cujo horario ja chegou e que ainda nao foi publicada, publica o Reel na conta
indicada usando a Graph API do Instagram (via Pagina do Facebook).

Segredo necessario (GitHub > Settings > Secrets > Actions):
  CONTAS_JSON = {"wattentia": {"ig_id": "...", "token": "..."}, ...}
"""

import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

GRAPH = "https://graph.facebook.com/v21.0"
FUSO = ZoneInfo("America/Sao_Paulo")
RAIZ = Path(__file__).resolve().parent
AGENDA = RAIZ / "agenda.csv"
LEGENDAS = RAIZ / "legendas"
ESTADO = RAIZ / "publicados.json"
TAG_VIDEOS = "videos"
MAX_TENTATIVAS = 3
JANELA_ATRASO = timedelta(days=2)  # nao publica coisas agendadas ha mais de 2 dias


def log(msg: str) -> None:
    print(f"[{datetime.now(FUSO):%d/%m %H:%M:%S}] {msg}", flush=True)


def graph(method: str, path: str, params: dict) -> dict:
    data = urllib.parse.urlencode(params).encode()
    url = f"{GRAPH}/{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{data.decode()}")
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        corpo = e.read().decode(errors="replace")
        try:
            erro = json.loads(corpo).get("error", {})
            msg = erro.get("error_user_msg") or erro.get("message") or corpo
        except ValueError:
            msg = corpo
        raise RuntimeError(f"Graph API {e.code}: {msg}") from None


class SemRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def url_do_video(arquivo: str) -> str:
    """URL publica final (sem redirecionamento) do video na Release 'videos'."""
    repo = os.environ["GITHUB_REPOSITORY"]
    url = f"https://github.com/{repo}/releases/download/{TAG_VIDEOS}/{urllib.parse.quote(arquivo)}"
    opener = urllib.request.build_opener(SemRedirect)
    for _ in range(5):
        req = urllib.request.Request(url, method="HEAD")
        try:
            with opener.open(req, timeout=60) as resp:
                if resp.status == 200:
                    return url
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                url = e.headers["Location"]
                continue
            if e.code == 404:
                raise RuntimeError(f"Video '{arquivo}' nao encontrado na Release '{TAG_VIDEOS}'.") from None
            raise RuntimeError(f"Erro {e.code} ao achar o video '{arquivo}'.") from None
    return url


def publicar(conta: dict, arquivo: str, legenda: str) -> str:
    ig, token = conta["ig_id"], conta["token"]
    video = url_do_video(arquivo)
    log(f"  criando container ({arquivo})")
    cont = graph("POST", f"{ig}/media", {
        "media_type": "REELS",
        "video_url": video,
        "caption": legenda,
        "share_to_feed": "true",
        "access_token": token,
    })["id"]

    for _ in range(60):  # ate ~10 minutos processando
        time.sleep(10)
        st = graph("GET", cont, {"fields": "status_code,status", "access_token": token})
        codigo = st.get("status_code")
        if codigo == "FINISHED":
            break
        if codigo in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram recusou o video: {st.get('status')}")
    else:
        raise RuntimeError("Instagram demorou demais para processar o video.")

    log("  publicando")
    return graph("POST", f"{ig}/media_publish", {"creation_id": cont, "access_token": token})["id"]


def main() -> int:
    contas = json.loads(os.environ["CONTAS_JSON"])
    estado = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    agora = datetime.now(FUSO)
    falhas = 0

    with AGENDA.open(encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.DictReader(f))

    for n, linha in enumerate(linhas, start=2):
        quando_txt = (linha.get("quando") or "").strip()
        nome = (linha.get("conta") or "").strip().lstrip("@")
        arquivo = (linha.get("video") or "").strip()
        leg_arq = (linha.get("legenda") or "").strip()
        if not quando_txt or not nome or not arquivo:
            continue

        chave = f"{quando_txt}|{nome}|{arquivo}"
        reg = estado.get(chave, {})
        if reg.get("media_id") or reg.get("tentativas", 0) >= MAX_TENTATIVAS:
            continue

        try:
            quando = datetime.strptime(quando_txt, "%Y-%m-%d %H:%M").replace(tzinfo=FUSO)
        except ValueError:
            log(f"Linha {n}: data invalida '{quando_txt}' (use AAAA-MM-DD HH:MM)")
            continue
        if quando > agora or agora - quando > JANELA_ATRASO:
            continue

        log(f"Linha {n}: @{nome} <- {arquivo} (agendado {quando_txt})")
        try:
            if nome not in contas:
                raise RuntimeError(f"Conta '{nome}' nao esta no segredo CONTAS_JSON.")
            legenda = (LEGENDAS / leg_arq).read_text(encoding="utf-8").strip() if leg_arq else ""
            media_id = publicar(contas[nome], arquivo, legenda)
            estado[chave] = {"media_id": media_id, "publicado_em": datetime.now(FUSO).isoformat(timespec="seconds")}
            log(f"  OK! publicado (id {media_id})")
        except Exception as e:  # noqa: BLE001
            falhas += 1
            reg["tentativas"] = reg.get("tentativas", 0) + 1
            reg["ultimo_erro"] = str(e)[:500]
            estado[chave] = reg
            log(f"  FALHOU (tentativa {reg['tentativas']}/{MAX_TENTATIVAS}): {e}")

        ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if not falhas:
        log("Nada pendente com erro.")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
