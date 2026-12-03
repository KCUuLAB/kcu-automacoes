# Conselho: o ChatGPT e o Gemini a rever o Claude

Antes de uma tarefa grande, o Claude Code escreve o plano num `.md`. O **ChatGPT** (pelo Codex CLI) e o **Gemini** (pelo Gemini CLI) revêem-no, depois cada um lê a crítica do outro, e no fim sai uma síntese do que os dois acham. Quem decide e faz continua a ser o Claude.

```mermaid
flowchart LR
    claude["🤖 Claude Code<br/>escreve o plano"] --> r1["Ronda 1<br/>ChatGPT e Gemini revêem"]
    r1 --> r2["Ronda 2<br/>cada um lê o outro"]
    r2 --> acordo["Acordo<br/>[Ambos] [Discordam] [Só X]"]
    acordo --> claude2["🤖 Claude decide<br/>e faz a tarefa"]
```

## O que está aqui

| Ficheiro | O que faz |
|---|---|
| `conselho.py` | O motor: duas rondas em paralelo e a síntese. Recusa documentos com chaves. O Codex corre em modo só de leitura e o Gemini sem ferramentas de escrita, web ou terminal. |
| `test_conselho.py` | 14 testes, sem gastar quota (os dois CLI são simulados). |
| `SKILL.md` | A skill `conselho` para o Claude Code. |
| `conselho_hook.py` | Opcional: lembra o Claude de usar o conselho em cada pedido grande. |

## Instalar

1. Os dois CLI (precisas do Node.js):
   ```powershell
   npm install -g @openai/codex @google/gemini-cli
   ```
2. Entra nas contas:
   - **ChatGPT:** `codex login --device-auth` (precisa de uma subscrição do ChatGPT; nas definições de segurança da conta liga o início de sessão com código de dispositivo).
   - **Gemini:** corre `gemini` e escolhe *Login with Google*, ou põe uma chave grátis do Google AI Studio na variável `GEMINI_API_KEY`.
3. Testa sem gastar nada: `python -m pytest test_conselho.py`
4. Copia o `SKILL.md` para `~/.claude/skills/conselho/SKILL.md` e troca `<pasta do conselho>` pelo sítio onde puseste esta pasta.

## Usar

```powershell
python conselho.py plano.md
```

O resultado fica em `plano-resultado.md`. No Claude Code basta pedir «passa isto pelo conselho» ou escrever `/conselho <pedido>`.

### Aviso automático (opcional)

Em `~/.claude/settings.json`, junta o hook ao evento `UserPromptSubmit`:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      { "hooks": [ { "type": "command", "command": "python C:/caminho/para/conselho_hook.py" } ] }
    ]
  }
}
```

Para o desligar, cria um ficheiro `DESLIGADO` ao lado do `conselho_hook.py`. Numa mensagem só, começa-a por `!`.

## Cuidados

- O documento vai para a OpenAI e para a Google: **nunca** lá ponhas chaves, palavras-passe, IPs ou dados pessoais. O `conselho.py` recusa as chaves mais comuns, mas não apanha tudo.
- A quota grátis do Gemini é curta: um conselho por pedido chega.
- O conselho demora: conta com 5 a 15 minutos.
