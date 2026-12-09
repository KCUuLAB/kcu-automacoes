# Conselho: o ChatGPT e o Gemini a rever o Claude

Antes de uma tarefa grande, o Claude Code escreve o plano num `.md`. O **ChatGPT** (pelo Codex CLI) e o **Gemini** (pelo Gemini CLI) revêem-no em paralelo e no fim sai uma síntese do que os dois acham, a começar por um veredicto («Avança», «Avança com mudanças» ou «Não avances»). Para decisões grandes, `--cruzado` junta uma segunda ronda em que cada um lê a crítica do outro. Quem decide e faz continua a ser o Claude.

```mermaid
flowchart LR
    claude["🤖 Claude Code<br/>escreve o plano"] --> r1["Ronda 1<br/>ChatGPT e Gemini revêem"]
    r1 -. "--cruzado" .-> r2["Ronda 2<br/>cada um lê o outro"]
    r1 --> acordo
    r2 --> acordo["Acordo<br/>[Ambos] [Discordam] [Só X]"]
    acordo --> claude2["🤖 Claude decide<br/>e faz a tarefa"]
```

## O que está aqui

| Ficheiro | O que faz |
|---|---|
| `conselho.py` | O motor: uma ronda em paralelo (duas com `--cruzado`) e a síntese, em respostas curtas com formato fixo. Recusa documentos com chaves. O Codex corre em modo só de leitura e o Gemini sem ferramentas de escrita, web ou terminal. |
| `test_conselho.py` | 15 testes, sem gastar quota (os dois CLI são simulados). |
| `SKILL.md` | A skill `conselho` para o Claude Code. |
| `conselho_hook.py` | Opcional: lembra o Claude de usar o conselho em cada pedido grande. |

## Instalar

1. Os dois CLI (precisas do Node.js):
   ```powershell
   npm install -g @openai/codex @google/gemini-cli
   ```
2. Entra nas contas:
   - **ChatGPT:** `codex login --device-auth` (precisa de uma subscrição do ChatGPT; nas definições de segurança da conta liga o início de sessão com código de dispositivo).
   - **Gemini:** cria uma chave grátis no Google AI Studio e põe-na na variável `GEMINI_API_KEY` (ou numa linha `GEMINI_API_KEY=...` em `~/.gemini/.env`). O *Login with Google* não serve: o Gemini CLI deixou de aceitar contas pessoais a 18/06/2026, e o conselho corre o Gemini numa pasta própria onde essa sessão não chega. Com a chave grátis só os modelos *lite* têm quota que chegue, e é esses que o `conselho.py` usa primeiro.
3. Testa sem gastar nada: `python -m pytest test_conselho.py`
4. Copia o `SKILL.md` para `~/.claude/skills/conselho/SKILL.md` e troca `<pasta do conselho>` pelo sítio onde puseste esta pasta.

## Usar

```powershell
python conselho.py plano.md
```

Para uma decisão grande, com a segunda ronda e o raciocínio máximo do ChatGPT (gasta o dobro):

```powershell
python conselho.py plano.md --cruzado
```

O resultado fica em `plano-resultado.md`. Cada chamada tem 10 minutos (`--timeout` em segundos) e, acima de 8000 caracteres, o `conselho.py` avisa que o plano devia ser resumido. No Claude Code basta pedir «passa isto pelo conselho» ou escrever `/conselho <pedido>`.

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
