# Nome da solução do grupo

Repositório do grupo `[NÚMERO DO GRUPO]` no Hackathon do Onboarding 2027 do Inteli.

Pergunta norteadora do hackathon:

> Como fazer a comunidade se apropriar dos valores e das regras do Inteli e se autorregular?

## Problema

Resumo em duas ou três frases do problema da comunidade que o grupo escolheu. A versão completa fica em [docs/01-problema.md](docs/01-problema.md).

## Solução

Resumo em duas ou três frases do que a solução faz e para quem. A versão completa fica em [docs/04-solucao.md](docs/04-solucao.md).

## Documentação

| Arquivo | Conteúdo |
|---|---|
| [docs/01-problema.md](docs/01-problema.md) | O problema real da comunidade e as evidências de que ele existe |
| [docs/02-persona.md](docs/02-persona.md) | Para quem a solução foi pensada |
| [docs/03-regras.md](docs/03-regras.md) | Quais regras e valores do Inteli se aplicam e qual o propósito de cada um |
| [docs/04-solucao.md](docs/04-solucao.md) | Como a solução funciona, o que a IA faz nela e os limites conhecidos |
| [pitch/](pitch/) | Slides do pitch em PDF |

## Equipe

Cada integrante se adiciona nesta lista pelo próprio merge request. É o primeiro MR de todo mundo.

- Nome Sobrenome · curso · @usuario-no-gitlab

## Como rodar

Você precisa do Node.js LTS e do Git instalados.

```bash
npm install      # prepara o projeto (não baixa nada de fora)
npm run check    # confere Node, npm, Git, sua identidade no Git e o acesso ao GitLab
npm run dev      # abre o protótipo no navegador
```

Para parar o protótipo, aperte `Ctrl+C` no terminal.

## Como trabalhamos

1. Toda tarefa vira uma issue.
2. Cada issue ganha uma branch no padrão `numero-descricao`, por exemplo `7-tela-de-registro`.
3. Commit, push e merge request para a `main`, com `Closes #7` na descrição.
4. Um colega ou um monitor revisa. Só depois disso o MR entra na `main`, e a branch é apagada.
5. A IA pode escrever código e rodar comandos, mas quem responde pelo diff é quem abre o MR. O campo "Uso de IA" do MR é obrigatório.
