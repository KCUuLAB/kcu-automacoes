# O que mudou

Cada versão fica ligada ao episódio em que foi mostrada. As ideias da comunidade levam o nome de quem as deu.

## Conselho mais curto: 2026-12-09

- **Conselho:** respostas curtas com formato fixo (veredicto, até 5 mudanças, riscos, o que está bem, perguntas ao dono) e uma síntese que começa pelo veredicto conjunto.
- **Conselho:** por defeito só há uma ronda; a segunda (cada um lê o outro) e o raciocínio máximo do ChatGPT passam para `--cruzado`, para decisões grandes. Esforço de raciocínio do Codex fixado em `high`, 10 minutos por chamada e aviso quando o plano passa dos 8000 caracteres. 15 testes.
- **README:** o episódio 01 entrou na tabela de episódios.
- **Conselho, README:** o Gemini entra com a chave grátis do Google AI Studio. Tirámos o *Login with Google*, que já não funciona com contas pessoais e que o `conselho.py` não usa.

## [ep01] Conselho de IAs: 2026-12-03

- **Conselho** (novo): o ChatGPT e o Gemini revêem o plano do Claude Code em duas rondas e fazem uma síntese. Skill para o Claude Code, aviso automático opcional e 14 testes sem gastar quota.

## Mudança de casa: 2026-12-03

- O repositório passou da KCU Services para o **KCU Lab** ([github.com/KCUuLAB](https://github.com/KCUuLAB)), onde ficam as ferramentas grátis que aparecem nos vídeos. Os links antigos continuam a funcionar. Se já o tinhas clonado: `git remote set-url origin https://github.com/KCUuLAB/kcu-automacoes`.

## [ep00] Primeira versão pública: 2026-11-24

- **Discord aprovações:** avisos e pedidos de aprovação com botões, só para os aprovadores da lista; API local com token e lista de IPs; modo empurrar (callback) e modo puxar; reserva de uso único; imagem com chave de 15 min; pode usar um bot só para isto ou uma segunda sessão (`Intents.none()`) de um bot que já tens.
- **Melhorias com IA:** issue ou ideia → análise com o Claude Code sem interface (`claude -p`) num git worktree, com ferramentas limitadas e a tua subscrição → PR + CI → Aprovar/Recusar no Discord → *squash merge* ou fecho com comentário.
- **Recetor de webhooks:** Cloudflare Worker que verifica webhooks no formato Standard Webhooks e os guarda numa fila; script de casa que os vai buscar, volta a verificar e entrega. 12 testes do Worker e testes das assinaturas do lado de casa.
- **n8n:** renovar tokens do Instagram (com a sonda), vigia de uptime, lembretes do que caduca (TLS, domínio, tokens), publicar no Instagram com aprovação no Discord e aviso de erros dos workflows.
