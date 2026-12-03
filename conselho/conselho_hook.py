"""Hook UserPromptSubmit do Claude Code: conselho automático.

A cada mensagem tua, lembra o Claude de passar o plano pelo conselho (ChatGPT + Gemini,
skill «conselho») antes de fazer uma tarefa. Não diz nada quando:
  - existe um ficheiro DESLIGADO ao lado deste script (interruptor);
  - a mensagem começa por «!» (por exemplo «!rápido ...») ou por «/» (comandos);
  - a mensagem é curta (aprovações e respostas como «sim», «ok»).
Teste: python conselho_hook.py --teste
"""
import json
import os
import sys

DESLIGADO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DESLIGADO")
CURTA = 40  # caracteres: abaixo disto é conversa ou aprovação

AVISO = (
    "Conselho automático LIGADO. Se esta mensagem pede uma tarefa substantiva (criar, mudar, "
    "corrigir, instalar, configurar, decidir algo com impacto), ANTES de executar usa a skill "
    "«conselho»: escreve o pedido e o plano, passa-os pelo ChatGPT e pelo Gemini, mostra o resumo "
    "do que mudou e depois faz a tarefa com o plano revisto. As regras de pedir confirmação antes "
    "de publicar ou apagar continuam. NÃO uses o conselho para: perguntas, conversa, aprovações, "
    "seguimento de uma tarefa já revista nesta sessão, ou coisas de poucos passos. Na dúvida, usa."
)


def decidir(prompt: str, desligado: bool) -> str:
    """Devolve o texto a injetar, ou '' para não dizer nada."""
    p = (prompt or "").strip()
    if desligado or not p or p[0] in "!/" or len(p) < CURTA:
        return ""
    return AVISO


def main() -> None:
    try:
        dados = json.load(sys.stdin)
    except Exception:
        return  # entrada estranha: não atrapalha a mensagem
    txt = decidir(dados.get("prompt", ""), os.path.exists(DESLIGADO))
    if txt:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": txt}}, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["--teste"]:
        assert decidir("sim", False) == ""
        assert decidir("!rápido muda o nome do ficheiro de teste para outro nome qualquer", False) == ""
        assert decidir("/conselho quero um script que organize as transferências", False) == ""
        longo = "quero um script que organize as minhas transferências por tipo de ficheiro"
        assert decidir(longo, False) == AVISO
        assert decidir(longo, True) == ""
        print("ok")
    else:
        main()
