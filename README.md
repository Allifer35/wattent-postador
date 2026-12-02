# Postador automático de Reels — Wattent IA

Publica Reels sozinho nas contas **@wattentia**, **@wattentia_es** e **@wattentia_br**,
rodando de graça no GitHub Actions. O computador pode ficar desligado.

## Como funciona
1. Os vídeos ficam na Release **`videos`** deste repositório.
2. A legenda de cada post é um arquivo `.txt` na pasta **`legendas/`**.
3. A **`agenda.csv`** diz o que postar, quando e onde.
4. A cada 15 minutos o GitHub confere a agenda e publica o que já chegou na hora.
5. O que já foi publicado fica anotado em **`publicados.json`** (não publica duas vezes).

## A agenda (`agenda.csv`)
```
quando,conta,video,legenda
2026-12-03 18:00,wattentia_br,Wattent-IA-Meio-do-Atendimento-PT-Reels.mp4,meio-do-atendimento-PT.txt
```
- **quando**: `AAAA-MM-DD HH:MM`, no horário de Brasília.
- **conta**: `wattentia`, `wattentia_es` ou `wattentia_br`.
- **video**: nome exato do arquivo na Release `videos`.
- **legenda**: nome do arquivo em `legendas/` (pode deixar vazio).

## Regras
- Se der erro, tenta de novo até 3 vezes (a cada 15 min) e depois desiste daquele post.
  O motivo fica em `publicados.json` e o GitHub manda um e-mail avisando.
- Posts agendados há mais de 2 dias e não publicados são ignorados.
- O GitHub pode atrasar alguns minutos.
- Para rodar na hora: aba **Actions → Postar Reels agendados → Run workflow**.

## Segredo
`CONTAS_JSON` (Settings → Secrets and variables → Actions) guarda o ID e a chave de cada conta.
Nunca coloque essas chaves em arquivos do repositório.
