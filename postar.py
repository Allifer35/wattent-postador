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


class VideoAusente(RuntimeError):
    pass


def gh_api(method: str, url: str, data: bytes | None = None, ctype: str = "application/json") -> dict:
    req = urllib.request.Request(url, data=data, method=method, headers={
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github+json",
        "Content-Type": ctype,
    })
    with urllib.request.urlopen(req, timeout=600) as resp:
        return json.loads(resp.read() or b"{}")


def trazer_do_drive(arquivo: str, drive_id: str) -> None:
    """Baixa o video do Google Drive (pasta com link publico) e anexa na Release 'videos'."""
    log(f"  baixando do Drive ({drive_id})")
    url = f"https://drive.usercontent.google.com/download?id={drive_id}&export=download&confirm=t"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=600) as resp:
        dados = resp.read()
    if len(dados) < 500_000 or dados[4:8] != b"ftyp":
        raise RuntimeError("O Drive nao entregou o video (confira se a pasta continua com link publico).")
    repo = os.environ["GITHUB_REPOSITORY"]
    rel = gh_api("GET", f"https://api.github.com/repos/{repo}/releases/tags/{TAG_VIDEOS}")
    log(f"  enviando para a Release ({len(dados) // 1_000_000} MB)")
    gh_api("POST", f"https://uploads.github.com/repos/{repo}/releases/{rel['id']}/assets?name={urllib.parse.quote(arquivo)}",
           data=dados, ctype="video/mp4")


def url_do_video(arquivo: str, drive_id: str = "") -> str:
    try:
        return _url_do_video(arquivo)
    except VideoAusente:
        if not drive_id:
            raise
        trazer_do_drive(arquivo, drive_id)
        for _ in range(24):  # o link novo pode levar alguns segundos para aparecer
            time.sleep(5)
            try:
                return _url_do_video(arquivo)
            except VideoAusente:
                pass
        return _url_do_video(arquivo)


def _url_do_video(arquivo: str) -> str:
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
                raise VideoAusente(f"Video '{arquivo}' nao encontrado na Release '{TAG_VIDEOS}'.") from None
            raise RuntimeError(f"Erro {e.code} ao achar o video '{arquivo}'.") from None
    return url


def publicar(conta: dict, arquivo: str, legenda: str, drive_id: str = "") -> str:
    ig, token = conta["ig_id"], conta["token"]
    video = url_do_video(arquivo, drive_id)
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
            media_id = publicar(contas[nome], arquivo, legenda, (linha.get("drive") or "").strip())
            estado[chave] = {"media_id": media_id, "publicado_em": datetime.now(FUSO).isoformat(timespec="seconds")}
            log(f"  OK! publicado (id {media_id})")
        except VideoAusente:
            # video ainda subindo para a Release: espera o proximo ciclo sem gastar tentativa
            log("  video ainda nao chegou na Release, tento no proximo ciclo")
            continue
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


def pendentes() -> int:
    """Quantos posts ainda faltam (futuros ou dentro da janela de atraso)."""
    estado = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    agora = datetime.now(FUSO)
    n = 0
    with AGENDA.open(encoding="utf-8-sig", newline="") as f:
        for linha in csv.DictReader(f):
            q, c, v = (linha.get("quando") or "").strip(), (linha.get("conta") or "").strip().lstrip("@"), (linha.get("video") or "").strip()
            if not q or not c or not v:
                continue
            reg = estado.get(f"{q}|{c}|{v}", {})
            if reg.get("media_id") or reg.get("tentativas", 0) >= MAX_TENTATIVAS:
                continue
            try:
                quando = datetime.strptime(q, "%Y-%m-%d %H:%M").replace(tzinfo=FUSO)
            except ValueError:
                continue
            if agora - quando <= JANELA_ATRASO:
                n += 1
    return n


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--pendentes":
        print(pendentes())
        sys.exit(0)
    sys.exit(main())
