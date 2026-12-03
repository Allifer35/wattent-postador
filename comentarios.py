"""Lista e responde comentarios dos 3 perfis do Instagram (Wattent IA).

Uso:
  python -X utf8 comentarios.py listar [dias]          -> JSON com comentarios ainda sem resposta (padrao: 14 dias)
  python -X utf8 comentarios.py responder CONTA COMMENT_ID "texto"
  python -X utf8 comentarios.py contas                 -> confere se os tokens funcionam

Tokens: C:\\Users\\allifer\\trypost-download\\secrets\\contas.json  ({conta: {ig_id, token}})
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

GRAPH = "https://graph.facebook.com/v21.0"
CONTAS = r"C:\Users\allifer\trypost-download\secrets\contas.json"
IDIOMA = {"wattentia_br": "PT", "wattentia": "EN", "wattentia_es": "ES"}


def graph(method, path, token, **params):
    params["access_token"] = token
    data = urllib.parse.urlencode(params)
    if method == "GET":
        req = urllib.request.Request(f"{GRAPH}/{path}?{data}")
    else:
        req = urllib.request.Request(f"{GRAPH}/{path}", data=data.encode(), method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        corpo = e.read().decode(errors="replace")
        try:
            msg = json.loads(corpo)["error"].get("message", corpo)
        except (ValueError, KeyError):
            msg = corpo
        raise SystemExit(f"Erro da API ({e.code}): {msg}")


def paginas(path, token, **params):
    res = graph("GET", path, token, **params)
    while True:
        yield from res.get("data", [])
        prox = res.get("paging", {}).get("next")
        if not prox:
            return
        with urllib.request.urlopen(prox, timeout=60) as r:
            res = json.loads(r.read())


def contas():
    todas = json.load(open(CONTAS, encoding="utf-8"))
    return {n: c for n, c in todas.items() if n in IDIOMA}  # so os 3 perfis da Wattent


def listar(dias=14):
    limite = datetime.now(timezone.utc) - timedelta(days=dias)
    saida = []
    for nome, c in contas().items():
        tok = c["token"]
        for m in paginas(f"{c['ig_id']}/media", tok, fields="id,caption,permalink,timestamp,comments_count", limit=50):
            if datetime.strptime(m["timestamp"], "%Y-%m-%dT%H:%M:%S%z") < limite:
                break
            if not m.get("comments_count"):
                continue
            for cm in paginas(f"{m['id']}/comments", tok, limit=50,
                              fields="id,text,username,from{id,username},timestamp,like_count,replies{id,text,username,from{id},timestamp}"):
                if cm.get("username") == nome or cm.get("from", {}).get("id") == c["ig_id"]:
                    continue  # comentario do proprio perfil
                if not (cm.get("username") or cm.get("from")) and (cm.get("text") or "").strip() == (m.get("caption") or "").strip():
                    continue  # legenda repetida como comentario pelo proprio perfil
                respostas = cm.get("replies", {}).get("data", [])
                if any(r.get("username") == nome or r.get("from", {}).get("id") == c["ig_id"] for r in respostas):
                    continue  # ja respondido pelo perfil
                saida.append({
                    "conta": nome,
                    "idioma_perfil": IDIOMA.get(nome, "?"),
                    "comment_id": cm["id"],
                    "autor": cm.get("username") or cm.get("from", {}).get("username"),
                    "texto": cm.get("text", ""),
                    "quando": cm.get("timestamp"),
                    "respostas_de_outros": [f"@{r.get('username')}: {r.get('text')}" for r in respostas],
                    "post": m.get("permalink"),
                    "legenda_do_post": (m.get("caption") or "")[:160],
                })
    print(json.dumps({"total": len(saida), "comentarios": saida}, ensure_ascii=False, indent=1))


def responder(conta, comment_id, texto):
    c = contas()[conta]
    r = graph("POST", f"{comment_id}/replies", c["token"], message=texto)
    print(json.dumps({"ok": True, "conta": conta, "comment_id": comment_id, "resposta_id": r.get("id")}))


def checar():
    for nome, c in contas().items():
        r = graph("GET", c["ig_id"], c["token"], fields="username,followers_count,media_count")
        print(nome, r)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "listar":
        listar(int(a[1]) if len(a) > 1 else 14)
    elif len(a) == 4 and a[0] == "responder":
        responder(a[1], a[2], a[3])
    elif a and a[0] == "contas":
        checar()
    else:
        print(__doc__)
        sys.exit(1)
