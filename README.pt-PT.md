<div align="center"><a name="readme-top"></a>

<img src=".github/capa.png" alt="KCU Automações" width="100%">

# KCU Automações

**Automações com aprovação no Discord: IA, webhooks e workflows n8n.**

[English](README.md) · **Português (Portugal)**

[▶️ YouTube](https://www.youtube.com/@KCUuLab) · [💬 Discord](https://discord.gg/PB48nVT9Ze) · [🎬 KCU Estúdio](https://whop.com/kcu-estudio-8e1c/) · [💡 Ideias](https://github.com/orgs/KCUuLAB/discussions/categories/ideas)

[![Verificar](https://github.com/KCUuLAB/kcu-automacoes/actions/workflows/verificar.yml/badge.svg)](https://github.com/KCUuLAB/kcu-automacoes/actions/workflows/verificar.yml) [![][licenca]](LICENSE) [![][commit]](https://github.com/KCUuLAB/kcu-automacoes/commits) [![][discord]][discord-link] [![][youtube]][youtube-link] [![][instagram]][instagram-link]

</div>

<details>
<summary><kbd>Índice</kbd></summary>

- [Como encaixa](#como-encaixa)
- [O que está aqui](#o-que-está-aqui)
- [Princípios](#princípios)
- [Começar](#começar)
- [Episódios](#episódios)
- [FAQ](#faq)
- [Mais do KCU Lab](#mais-do-kcu-lab)
- [💬 Comunidade](#-comunidade)
- [Licença](#licença)

</details>

**As automações que trabalham por nós, mas nunca decidem por nós.** A IA analisa pedidos no GitHub e prepara pull requests, o n8n prepara publicações e vigia o que é público, os webhooks chegam mesmo com o site protegido contra robôs. Tudo o que é importante passa por um **botão no Discord**, e só carregam nele as pessoas que escolheres.

> Cada pasta é independente e vem sem chaves nem endereços. Pega, lê, adapta ao teu.

## Como encaixa

```mermaid
flowchart LR
    gh["🐙 GitHub<br/>issues e ideias"] --> mel["🛠️ melhorias-com-ia<br/>claude -p num worktree"]
    mel -- "PR + CI" --> gh
    pasta["📁 Pasta no PC<br/>imagem + legenda"] --> n8n["⚙️ n8n<br/>workflows"]
    forn["🛒 Webhooks<br/>(ex.: loja)"] --> worker["☁️ recetor-webhooks-worker<br/>Cloudflare"]
    worker -- "a casa vai buscar" --> n8n
    sonda["🔌 sonda<br/>tokens, TLS, túnel"] <--> n8n
    mel -- "pedir aprovação" --> apr["🔘 discord-aprovacoes<br/>API local + botões"]
    n8n -- "avisos e aprovações" --> apr
    apr --> discord["💬 Discord<br/>#alertas · #aprovacoes · #melhorias"]
    discord -- "clique de um aprovador" --> apr
    apr -- "decisão" --> mel
    apr -- "decisão" --> n8n
    n8n -- "só depois do clique" --> ig["📸 Instagram"]
```

## O que está aqui

| Pasta | O que faz | Corre em |
|---|---|---|
| [`discord-aprovacoes`](discord-aprovacoes) | Avisos e pedidos de aprovação com botões num canal do Discord; só os aprovadores da lista podem carregar. API local (`/aviso`, `/aprovacao`) com token e lista de IPs, estado em SQLite, serviço systemd. | Linux (VM, LXC, Raspberry Pi) |
| [`melhorias-com-ia`](melhorias-com-ia) | Issue ou ideia no GitHub → análise com o Claude Code sem interface (a tua subscrição) num git worktree → PR + CI → **Aprovar/Recusar** no Discord → junta ou fecha com um comentário educado. | o teu PC (Windows ou Linux) |
| [`recetor-webhooks-worker`](recetor-webhooks-worker) | Cloudflare Worker que recebe webhooks assinados (Standard Webhooks), guarda-os numa fila e deixa a casa ir buscá-los. Resolve o 403 do *Bot Fight Mode*. Com testes. | Cloudflare + Linux |
| [`conselho`](conselho) | Antes de uma tarefa grande, o ChatGPT (Codex CLI) e o Gemini (Gemini CLI) revêem o plano do Claude Code (e, com `--cruzado`, revêem-se um ao outro); sai um veredicto e uma síntese com onde concordam e onde não. Skill e aviso automático incluídos, com testes. | o teu PC (Windows ou Linux) |
| [`n8n`](n8n) | Workflows prontos a importar: renovar tokens do Instagram, vigia de uptime, lembretes do que caduca, publicar no Instagram com aprovação, avisar erros. E a sonda que os ajuda. | n8n em Docker |

Cada pasta tem o seu README: o que faz, o que precisas, como instalar, a configuração, como testar e como desligar.

## Princípios

- **Nada público sem um clique humano.** Nem um PR no ramo principal, nem um comentário numa issue, nem uma publicação no Instagram. A IA e os workflows preparam; uma pessoa da lista de aprovadores decide.
- **Uma vez só.** Cada aprovação só pode ser executada uma vez (`reservar`): dois cliques, um callback repetido ou uma tarefa agendada nunca fazem nada a dobrar.
- **Nunca falar com clientes sozinho.** Estas automações não mandam mensagens a ninguém em teu nome. Avisam-te a ti.
- **Nunca gastar dinheiro.** Nada aqui compra, paga ou mexe em preços. A análise com IA usa o login da tua subscrição do Claude e tira do ambiente qualquer chave de API paga (`ANTHROPIC_*`). O Worker cabe no plano gratuito da Cloudflare.
- **Segredos só em ficheiros de ambiente** (`chmod 600`) ou variáveis de utilizador, nunca no código nem nos JSON. Os exemplos (`.env.exemplo`, `config.exemplo.json`) não têm valores. O `.gitignore` deixa de fora os ficheiros reais.
- **APIs só na rede de casa**, com token **e** lista de IPs. O que tem de estar na Internet (o Worker, o webhook da imagem do Instagram) só aceita pedidos assinados ou com uma chave de uso curto.
- **Testar sem consequências.** Tudo tem um modo `[teste]`: cliques simulados, contentores do Instagram que nunca são publicados, avisos marcados.

## Começar

1. Instala o [`discord-aprovacoes`](discord-aprovacoes) e confirma com `ferramenta.py aviso-teste alertas`.
2. Escolhe o resto pela ordem que te der jeito. Nem tudo precisa do `discord-aprovacoes`:

| Componente | Obrigatório | Opcional | Como testar |
|---|---|---|---|
| [`discord-aprovacoes`](discord-aprovacoes) | Linux com systemd, Python 3.10+, um bot do Discord | — | `ferramenta.py aviso-teste alertas` |
| [`melhorias-com-ia`](melhorias-com-ia) | `discord-aprovacoes`, Git, GitHub CLI, Claude Code, CI no repositório | — | uma issue de teste, recusada no Discord |
| [`recetor-webhooks-worker`](recetor-webhooks-worker) | conta Cloudflare, Node.js 20+, um Linux em casa | `discord-aprovacoes`, para avisos de falhas | `node teste.mjs` e `python teste_puxar.py` |
| [`conselho`](conselho) | Python, Codex CLI ou Gemini CLI | o outro revisor; a skill do Claude Code | `python -m unittest test_conselho` |
| [`n8n`](n8n) | n8n em Docker, `discord-aprovacoes` para avisos e aprovações | a [`sonda`](n8n/sonda), só para os tokens e os prazos | execução à mão no n8n, com `[teste]` |

<div align="right">

[![][voltar]](#readme-top)

</div>

## Episódios

| Ep. | Vídeo | Código | O que mudou |
|---|---|---|---|
| 00 | *em breve* | [ep00](../../tree/ep00) | Primeira versão pública |
| 01 | *em breve* | [ep01](../../tree/ep01) | Conselho de IAs |

O que mudou em cada versão está no [CHANGELOG](CHANGELOG.md).

## FAQ

**Preciso de tudo isto?**
Não. O `conselho` e o `recetor-webhooks-worker` funcionam sozinhos. Os outros usam o `discord-aprovacoes` para avisar e pedir aprovação. Os workflows de *uptime* e prazos, por exemplo, só precisam dele e do n8n.

**Posso usar o bot que já tenho no servidor?**
Podes: o serviço liga-se como uma segunda sessão com `Intents.none()` e só trata os botões com o seu prefixo. Os cuidados estão no [README do discord-aprovacoes](discord-aprovacoes#opção-b--uma-segunda-sessão-de-um-bot-que-já-tens). Se não quiseres pensar nisso, cria um bot só para isto.

**A IA pode fazer asneiras no meu repositório?**
Pode propor asneiras, não as pode juntar. Corre num worktree separado, só lê e edita ficheiros (sem terminal nem web), as regras recusam alterações grandes, em caminhos proibidos ou com dados privados, e o ramo principal só muda com o teu clique e o CI verde.

**Quanto custa?**
Com uma subscrição do Claude que já tenhas, o plano gratuito da Cloudflare e o n8n *self-hosted*: 0 € extra.

**Funciona com Slack ou Telegram em vez do Discord?**
Não tal como está. A lógica (estado, reserva, callbacks) está separada do desenho da mensagem em [`aprovacao.py`](discord-aprovacoes/aprovacao.py), por isso dá para adaptar.

**Tenho uma ideia.**
Vai às [Discussions](https://github.com/orgs/KCUuLAB/discussions/categories/ideas).

## Mais do KCU Lab

O guia para montares um servidor em casa é o [kcu-stack](https://github.com/KCUuLAB/kcu-stack). Outras ferramentas em [github.com/KCUuLAB](https://github.com/KCUuLAB) e os vídeos no [YouTube](https://www.youtube.com/@KCUuLab).

## 💬 Comunidade

| | |
|---|---|
| 💬 **[Discord do KCU Estúdio](https://discord.gg/PB48nVT9Ze)** | Conversa, tira dúvidas e pede ajuda privada por ticket. |
| 💡 **[Ideias no GitHub](https://github.com/orgs/KCUuLAB/discussions/categories/ideas)** | Propõe melhorias: as boas entram, com o teu nome. |
| ▶️ **[KCU Lab no YouTube](https://www.youtube.com/@KCUuLab)** | Vídeos completos, do início ao fim, sem cortes. |

<div align="right">

[![][voltar]](#readme-top)

</div>

## Licença

[PolyForm Noncommercial 1.0.0](LICENSE): podes usar, estudar, alterar e partilhar **para uso pessoal e sem fins comerciais**. Vender, revender ou usar isto num negócio precisa de autorização: fala connosco no Instagram [@kcuu.lab](https://www.instagram.com/kcuu.lab).

**Marca e imagens:** o nome KCU, os logótipos e as imagens dos produtos são do KCU Lab, com todos os direitos reservados. A licença cobre só o código e a documentação. Ver [MARCA.md](MARCA.md).

<div align="right">

[![][voltar]](#readme-top)

</div>

[voltar]: https://img.shields.io/badge/VOLTAR_AO_TOPO-151515?style=flat-square&labelColor=black
[discord]: https://img.shields.io/badge/Discord-comunidade-5865F2?style=flat-square&labelColor=black&logo=discord&logoColor=white
[discord-link]: https://discord.gg/PB48nVT9Ze
[instagram]: https://img.shields.io/badge/Instagram-kcuu.lab-E4405F?style=flat-square&labelColor=black&logo=instagram&logoColor=white
[instagram-link]: https://www.instagram.com/kcuu.lab/
[youtube]: https://img.shields.io/badge/YouTube-KCU_Lab-FF0000?style=flat-square&labelColor=black&logo=youtube&logoColor=white
[youtube-link]: https://www.youtube.com/@KCUuLab
[loja]: https://img.shields.io/badge/Loja-Whop-FA4616?style=flat-square&labelColor=black
[loja-link]: https://whop.com/kcu-services/
[licenca]: https://img.shields.io/badge/licença-PolyForm_NC_1.0-E2B04A?style=flat-square&labelColor=black
[commit]: https://img.shields.io/github/last-commit/KCUuLAB/kcu-automacoes?style=flat-square&labelColor=black&color=E2B04A&label=atualizado
