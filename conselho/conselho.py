"""Conselho: o ChatGPT (Codex CLI) e o Gemini (Gemini CLI) revêem o rascunho do Claude.

Uso: python conselho.py entrada.md [-o saida.md] [--timeout 600] [--cruzado]
Ronda 1 (paralela): cada um revê o rascunho. Ronda 2 (só com --cruzado): cada um lê a crítica do outro.
Acordo: síntese curta (ChatGPT, ou Gemini se o ChatGPT falhar) das duas listas finais.
Código de saída: 0 se pelo menos um respondeu na ronda 1, 1 se os dois falharam, 2 erro de uso.
"""
import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
GEMINI_MODELOS = ["gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-3-flash-preview"]
CODEX_ESFORCO = "high"   # bom raciocínio sem gastar tanto; xhigh só com --cruzado (decisões grandes)
# (?<!...) evita apanhar palavras como task-scheduler ou risk-assessment
CHAVES = re.compile(r"(?<![A-Za-z0-9])(?:AQ\.[A-Za-z0-9_\-.]{8,}|sk-[A-Za-z0-9_\-]{8,}|AIza[0-9A-Za-z_\-]{20,}"
                    r"|AKIA[0-9A-Z]{16}|github_pat_\w{20,}|gh[pousr]_[A-Za-z0-9]{20,})|\beyJ[\w-]{8,}\.eyJ[\w-]*")
# O Gemini em modo plan ainda tem estas; um documento com injeção não deve poder usá-las.
GEMINI_BLOQUEADAS = ["write_file", "replace", "exit_plan_mode", "invoke_agent", "google_web_search",
                     "web_fetch", "run_shell_command", "save_memory"]

REGRAS = (
    "REGRAS: não executes comandos, não leias nem alteres ficheiros, não uses ferramentas. "
    "Só revês o texto que te dou. Responde só em português de Portugal, direto e concreto."
)

R1 = REGRAS + """

Abaixo está um documento com o PEDIDO do dono e o RASCUNHO do Claude (o pedido como ele o entendeu e o plano).
Verifica tudo o que o Claude disse: erros, o que falta, riscos e se o plano cumpre mesmo o pedido.
Responde EXATAMENTE com estas secções Markdown, por esta ordem, no máximo ~350 palavras no total:
### Veredicto
(uma linha: «Avança», «Avança com mudanças» ou «Não avances», e porquê numa frase)
### Mudanças ao plano
(no máximo 5, numeradas por prioridade; cada uma: o quê · porquê · como se confirma que ficou bem)
### Riscos
(no máximo 3; cada um com impacto alto/médio/baixo)
### O que está bem
(no máximo 3 pontos curtos)
### Perguntas ao dono
(só decisões que só o dono pode tomar; no máximo 2; escreve «Nenhuma» se não houver)

=== DOCUMENTO ===
{doc}
"""

R2 = REGRAS + """

És o {eu}. Abaixo estão o documento original, a tua crítica e a crítica do {outro}.
Lê a crítica do {outro} e responde EXATAMENTE com estas secções Markdown:
### Concordo com o {outro}
### Discordo do {outro} (e porquê)
### Lista final de mudanças
(lista numerada, por ordem de importância, juntando o que aceitas das duas críticas)

=== DOCUMENTO ===
{doc}

=== A TUA CRÍTICA ({eu}) ===
{minha}

=== CRÍTICA DO {outro} ===
{dele}
"""

SINTESE = REGRAS + """

Começa por uma linha «**Veredicto conjunto:** …» (se discordam no veredicto, diz os dois).
Depois junta estas duas listas finais numa só lista de consenso, numerada e por ordem de importância (no máximo 8 itens).
Cada item começa por [Ambos], [Só ChatGPT], [Só Gemini] ou [Discordam].
Usa [Discordam] quando um rejeita o que o outro propõe (vê também as secções «Discordo») ou quando
propõem formas diferentes de fazer a mesma coisa: um só item com as duas posições
(«ChatGPT: ...; Gemini: ...»), nunca dois itens separados. Só usa [Ambos] se concordam também no como.
Põe primeiro os [Ambos], depois os [Discordam]. Não acrescentes ideias novas. Só a lista, sem introdução.

=== LISTA FINAL DO ChatGPT ===
{a}

=== LISTA FINAL DO Gemini ===
{b}
"""


def limpar(texto):
    """Tira tudo o que pareça uma chave (AQ., sk-, AIza, AKIA, github_pat_, gh*_, JWT)."""
    return CHAVES.sub("[CHAVE REMOVIDA]", texto or "")


def correr(cmd, entrada, timeout, cwd, env=None):
    """Corre cmd com a entrada no stdin. Devolve (rc, stdout, stderr, passou_tempo).
    Se passar o tempo, mata a árvore toda (o .cmd lança node por baixo)."""
    p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, env=env)
    try:
        out, err = p.communicate(entrada.encode("utf-8"), timeout=max(timeout, 1))
        return p.returncode, out.decode("utf-8", "replace"), err.decode("utf-8", "replace"), False
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        p.kill()
        p.communicate()
        return -1, "", "", True


def porque(rc, err, passou):
    if passou:
        return "passou o limite de tempo (processo morto)"
    linhas = [l for l in err.splitlines() if l.strip() and "coucou" not in l.lower()
              and "256-color" not in l and not l.lstrip().startswith(("+", "At ", "CategoryInfo"))]
    return f"código {rc}: " + limpar(" | ".join(linhas[-3:]))[:400]


def exe(nome):
    return shutil.which(nome + ".cmd") or shutil.which(nome) or nome


def pedir_chatgpt(prompt, timeout, trabalho):
    """Devolve (ok, texto, info)."""
    vazia = trabalho / f"codex-{time.time_ns()}"
    vazia.mkdir(parents=True)
    saida = trabalho / f"{vazia.name}.txt"
    cmd = [exe("codex"), "exec", "--skip-git-repo-check", "--sandbox", "read-only", "--ephemeral",
           "-c", f'model_reasoning_effort="{"xhigh" if MAXIMO else CODEX_ESFORCO}"',
           "--color", "never", "-C", str(vazia), "-o", str(saida), "-"]
    rc, out, err, passou = correr(cmd, prompt, timeout, vazia)
    texto = saida.read_text("utf-8", "replace").strip() if saida.exists() else ""
    if rc == 0 and texto:
        return True, texto, "codex"
    return False, "", porque(rc, err or out, passou)


def casa_gemini(casa):
    """Casa própria (GEMINI_CLI_HOME) dentro da pasta de trabalho: os chats gravados ficam aí e são
    apagados no fim, e as definições só deixam ferramentas de leitura. A chave vem do .env verdadeiro
    só para o ambiente do processo (nunca para ficheiros)."""
    env = dict(os.environ)
    real = pathlib.Path.home() / ".gemini" / ".env"
    if real.is_file():
        for linha in real.read_text("utf-8", "replace").splitlines():
            k, sep, v = linha.strip().removeprefix("export ").partition("=")
            if sep and k.strip() and not k.startswith("#"):
                env.setdefault(k.strip(), v.strip().strip("\"'"))
    (casa / ".gemini").mkdir(parents=True, exist_ok=True)
    (casa / ".gemini" / "settings.json").write_text(
        json.dumps({"tools": {"exclude": GEMINI_BLOQUEADAS}}), "utf-8")
    env["GEMINI_CLI_HOME"] = str(casa)
    return env


def pedir_gemini(prompt, timeout, trabalho, modelos=GEMINI_MODELOS):
    """Tenta os modelos por ordem dentro do mesmo limite de tempo. Devolve (ok, texto, info)."""
    vazia = trabalho / f"gemini-{time.time_ns()}"
    vazia.mkdir(parents=True)
    env = casa_gemini(trabalho / f"{vazia.name}-casa")  # fora da vazia: o Gemini não a consegue ler
    fim = time.monotonic() + timeout
    falhas = []
    for m in modelos:
        resta = fim - time.monotonic()
        if resta < 5:
            falhas.append(f"{m}: sem tempo")
            break
        # -p em ASCII: passa pelo cmd.exe; o pedido verdadeiro vai no stdin.
        cmd = [exe("gemini"), "--skip-trust", "--approval-mode", "plan", "-m", m,
               "-p", "Segue as instrucoes do texto acima."]
        rc, out, err, passou = correr(cmd, prompt, resta, vazia, env)
        if rc == 0 and out.strip():
            return True, out.strip(), m + (f" (antes falhou: {' ; '.join(falhas)})" if falhas else "")
        falhas.append(f"{m}: {porque(rc, err or out, passou)}")
        if passou:
            break
    return False, "", " ; ".join(falhas)


MEMBROS = {"ChatGPT": pedir_chatgpt, "Gemini": pedir_gemini}


def chamar(membros, nome, prompt, timeout, trabalho):
    t0 = time.monotonic()
    try:
        ok, texto, info = membros[nome](prompt, timeout, trabalho)
    except Exception as e:  # um conselheiro partido não derruba o outro
        ok, texto, info = False, "", f"erro: {e}"
    s = round(time.monotonic() - t0)
    print(f"  {nome}: {'ok' if ok else 'FALHOU'} em {s} s ({limpar(info)[:200]})", flush=True)
    return {"ok": ok, "texto": limpar(texto), "info": limpar(info), "s": s}


def em_paralelo(membros, prompts, timeout, trabalho):
    with cf.ThreadPoolExecutor(len(prompts) or 1) as ex:
        fut = {n: ex.submit(chamar, membros, n, p, timeout, trabalho) for n, p in prompts.items()}
        return {n: f.result() for n, f in fut.items()}


MAXIMO = False   # --cruzado liga também o raciocínio máximo do ChatGPT


def conselho(doc, membros=MEMBROS, timeout=300, trabalho=None, cruzado=False):
    """Devolve (markdown, codigo_saida)."""
    trabalho = pathlib.Path(trabalho or AQUI / "trabalho" / dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    trabalho.mkdir(parents=True, exist_ok=True)
    nomes = list(membros)
    t0 = time.monotonic()
    try:
        print("Ronda 1...", flush=True)
        r1 = em_paralelo(membros, {n: R1.format(doc=doc) for n in nomes}, timeout, trabalho)
        vivos = [n for n in nomes if r1[n]["ok"]]

        r2 = {}
        if len(vivos) == 2 and cruzado:   # a ronda cruzada só quando se pede (--cruzado): gasta o dobro
            print("Ronda 2...", flush=True)
            a, b = vivos
            r2 = em_paralelo(membros, {
                a: R2.format(eu=a, outro=b, doc=doc, minha=r1[a]["texto"], dele=r1[b]["texto"]),
                b: R2.format(eu=b, outro=a, doc=doc, minha=r1[b]["texto"], dele=r1[a]["texto"]),
            }, timeout, trabalho)

        # lista final de cada um: a da ronda 2 se correu bem, senão a crítica da ronda 1
        finais = {n: (r2[n]["texto"] if n in r2 and r2[n]["ok"] else r1[n]["texto"]) for n in vivos}
        if len(vivos) == 2:
            print("Acordo...", flush=True)
            pedido = SINTESE.format(a=finais.get("ChatGPT", ""), b=finais.get("Gemini", ""))
            falhas = []
            for quem in sorted(vivos, key=lambda n: n != "ChatGPT"):  # ChatGPT primeiro, Gemini de reserva
                s = chamar(membros, quem, pedido, min(timeout, 180), trabalho)
                if s["ok"]:
                    break
                falhas.append(f"{quem}: {s['info']}")
            if s["ok"]:
                acordo = f"> Síntese feita pelo {quem} a partir das duas listas finais. Confirma com as rondas acima.\n\n{s['texto']}"
            else:
                acordo = (f"> A síntese falhou ({' ; '.join(falhas)}). Listas finais lado a lado, sem marcação:\n\n"
                          + "\n\n".join(f"#### {n}\n\n{finais[n]}" for n in vivos))
        elif len(vivos) == 1:
            acordo = (f"> Só o {vivos[0]} respondeu: não há verificação cruzada. "
                      f"Tudo o que está abaixo é [Só {vivos[0]}].\n\n{finais[vivos[0]]}")
        else:
            acordo = "> Os dois conselheiros falharam. Não há acordo."
    finally:
        for _ in range(10):  # o node do Gemini às vezes ainda segura a pasta uns instantes depois de sair
            shutil.rmtree(trabalho, ignore_errors=True)
            if not trabalho.exists():
                break
            time.sleep(1)

    estado = []
    for n in nomes:
        linha = f"- **{n}**, ronda 1: " + (f"ok ({r1[n]['info']}, {r1[n]['s']} s)" if r1[n]["ok"]
                                           else f"FALHOU: {r1[n]['info']}")
        if n in r2:
            linha += "; ronda 2: " + (f"ok ({r2[n]['s']} s)" if r2[n]["ok"] else f"FALHOU: {r2[n]['info']}")
        elif r1[n]["ok"] and cruzado:
            linha += "; ronda 2: não correu (o outro falhou na ronda 1)"
        estado.append(linha)

    partes = [
        "# Conselho: resultado",
        f"Data: {dt.datetime.now():%Y-%m-%d %H:%M}. Duração: {round(time.monotonic() - t0)} s.",
        "## Estado\n\n" + "\n".join(estado),
        "## Pedido\n\n" + doc.strip(),
    ]
    for ronda, res in (("Ronda 1", r1), ("Ronda 2", r2)):
        for n in nomes:
            if n in res:
                partes.append(f"## {ronda}: {n}\n\n" + (res[n]["texto"] if res[n]["ok"] else f"_Falhou: {res[n]['info']}_"))
    partes.append("## Acordo\n\n" + acordo)
    return limpar("\n\n".join(partes) + "\n"), (0 if vivos else 1)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Conselho ChatGPT + Gemini")
    ap.add_argument("entrada")
    ap.add_argument("-o", "--saida")
    ap.add_argument("--timeout", type=int, default=600, help="segundos por chamada")
    ap.add_argument("--cruzado", action="store_true", help="2.ª ronda: cada um lê a crítica do outro (decisões grandes)")
    a = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    entrada = pathlib.Path(a.entrada)
    if not entrada.is_file():
        print(f"Não encontro {entrada}", file=sys.stderr)
        return 2
    try:
        doc = entrada.read_text("utf-8-sig")
    except UnicodeDecodeError:
        print(f"{entrada} não está em UTF-8: grava-o em UTF-8 e volta a tentar.", file=sys.stderr)
        return 2
    global MAXIMO
    MAXIMO = a.cruzado
    if len(doc) > 8000:
        print(f"AVISO: o documento tem {len(doc)} caracteres; acima de 8000 gasta tokens sem melhorar o conselho. Resume-o.", flush=True)
    md, rc = conselho(doc, timeout=a.timeout, cruzado=a.cruzado)
    saida = pathlib.Path(a.saida or entrada.with_name(entrada.stem + "-resultado.md"))
    saida.write_text(md, "utf-8")
    print(f"Resultado: {saida}", flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main())
