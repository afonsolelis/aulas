# Template do repositório dos grupos · Onboarding 2027

A pasta `template-repositorio/` contém o repositório inicial que cada grupo do hackathon recebe no GitLab do Inteli. Este arquivo é para quem organiza o evento; os alunos não precisam lê-lo.

## Conteúdo

| Caminho | Para que serve |
|---|---|
| `README.md` | Problema, solução, equipe (cada aluno se adiciona por MR) e como rodar |
| `docs/01-problema.md` a `docs/04-solucao.md` | Roteiros da documentação, com perguntas-guia |
| `prototipo/` | App Node mínimo, sem dependências externas: `npm run dev` abre o navegador |
| `pitch/` | Onde vai o PDF do pitch |
| `scripts/check.js` | `npm run check`: confere Node, npm, Git, `user.name`, `user.email`, o remoto e o acesso ao GitLab, com ✅/❌ por item |
| `.gitlab/issue_templates/tarefa.md` | Template de issue |
| `.gitlab/merge_request_templates/padrao.md` | Template de MR com "Closes #", o campo obrigatório "Uso de IA" e o checklist de pronto |

O protótipo não depende de pacotes do npm. Assim, o `npm install` termina mesmo com a rede da sala sobrecarregada, e quem não programa consegue rodar o projeto no primeiro dia.

## Como transformar em template no GitLab

1. Crie um projeto vazio no grupo do evento no GitLab do Inteli, por exemplo `onboarding-2027/template`.
2. Copie o conteúdo de `template-repositorio/` para a raiz desse projeto, incluindo as pastas ocultas `.gitlab/` e o `.gitignore`, e faça o primeiro push.
3. Em **Settings > General > Templates** do grupo (ou em **New project > Create from template > Group**), marque o projeto como template.
4. Crie um projeto por grupo a partir do template (`grupo-01` a `grupo-NN`) e adicione os alunos e os monitores do grupo como **Developer**.
5. Em cada projeto, em **Settings > Repository > Protected branches**, deixe a `main` com **Allowed to merge: Maintainers** e **Allowed to push and merge: No one**.
6. Em **Settings > Merge requests**, marque **Enable "Delete source branch" option by default** e, se quiser exigir revisão, **Approvals required: 1**.

Os passos 4 a 6 podem ser automatizados com a API do GitLab. A decisão sobre quem é Maintainer em cada projeto (monitor ou professor) está em aberto: `[A CONFIRMAR]`.

## Teste antes do evento

Num computador com Windows e noutro com Mac, clone um projeto de grupo e rode:

```bash
npm install
npm run check
npm run dev
```

O `npm run check` só fica todo verde dentro de um clone com acesso ao GitLab. Fora de um repositório, ele aponta o item "Repositório remoto" com ❌ e diz o que fazer.
