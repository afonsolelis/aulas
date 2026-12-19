#!/usr/bin/env node
// Verifica se o computador está pronto para o hackathon.
// Uso: npm run check
// Cada item mostra ✅ (pronto) ou ❌ (falta algo) e, quando falta, o que fazer.
// O script não altera nada no computador: ele só consulta.

const { spawnSync } = require('child_process');

const NODE_MINIMO = 20;
const resultados = [];

function rodar(comando, args, opcoes = {}) {
  // No Windows, npm e git são resolvidos pelo shell (npm é um .cmd). Os argumentos
  // aqui são fixos, escritos neste arquivo, e por isso vão concatenados num só comando.
  const noWindows = process.platform === 'win32';
  const r = spawnSync(noWindows ? [comando, ...args].join(' ') : comando, noWindows ? [] : args, {
    encoding: 'utf8',
    shell: noWindows,
    stdio: ['ignore', 'pipe', 'pipe'],
    timeout: opcoes.timeout || 15000,
    env: { ...process.env, ...(opcoes.env || {}) },
  });
  return {
    ok: r.status === 0 && !r.error,
    saida: (r.stdout || '').trim(),
    erro: (r.stderr || '').trim() || (r.error ? r.error.message : ''),
    expirou: Boolean(r.error && r.error.code === 'ETIMEDOUT'),
  };
}

function registrar(ok, item, detalhe, comoResolver) {
  resultados.push({ ok, item, detalhe, comoResolver });
}

// 1. Node.js
const versaoNode = process.versions.node;
const maiorNode = Number(versaoNode.split('.')[0]);
registrar(
  maiorNode >= NODE_MINIMO,
  'Node.js',
  `versão ${versaoNode}`,
  `Instale a versão LTS em https://nodejs.org (é preciso a ${NODE_MINIMO} ou mais nova) e abra um terminal novo.`,
);

// 2. npm
const npm = rodar('npm', ['-v']);
registrar(
  npm.ok,
  'npm',
  npm.ok ? `versão ${npm.saida}` : 'não encontrado',
  'O npm vem junto com o Node.js. Reinstale o Node.js LTS e abra um terminal novo.',
);

// 3. Git
const git = rodar('git', ['--version']);
registrar(
  git.ok,
  'Git',
  git.ok ? git.saida.replace('git version ', 'versão ') : 'não encontrado',
  'Instale o Git: no Windows, em https://git-scm.com/download/win; no Mac, rode "xcode-select --install" ou "brew install git".',
);

// 4 e 5. Identidade no Git (aparece em cada commit)
if (git.ok) {
  const nome = rodar('git', ['config', 'user.name']);
  registrar(
    nome.ok && nome.saida.length > 0,
    'git config user.name',
    nome.saida || 'não configurado',
    'Rode: git config --global user.name "Seu Nome Completo"',
  );

  const email = rodar('git', ['config', 'user.email']);
  const pareceEmail = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email.saida);
  registrar(
    email.ok && pareceEmail,
    'git config user.email',
    email.saida || 'não configurado',
    'Rode: git config --global user.email "seu.email@sou.inteli.edu.br" (o mesmo e-mail da sua conta no GitLab do Inteli)',
  );

  // 6. Remoto configurado
  const dentroDoRepo = rodar('git', ['rev-parse', '--is-inside-work-tree']);
  const remoto = dentroDoRepo.ok ? rodar('git', ['remote', 'get-url', 'origin']) : { ok: false, saida: '' };
  registrar(
    remoto.ok,
    'Repositório remoto (origin)',
    remoto.ok ? remoto.saida : dentroDoRepo.ok ? 'sem remoto "origin"' : 'esta pasta não é um repositório Git',
    'Clone o repositório do grupo pelo GitLab ("Code" > "Clone with HTTPS") e rode o npm run check dentro da pasta clonada.',
  );

  // 7. Acesso ao remoto
  if (remoto.ok) {
    console.log('Testando o acesso ao GitLab (pode abrir uma janela pedindo login)...\n');
    const acesso = rodar('git', ['ls-remote', '--heads', 'origin'], {
      timeout: 90000,
      env: { GIT_TERMINAL_PROMPT: '0' },
    });
    registrar(
      acesso.ok,
      'Acesso ao GitLab',
      acesso.ok ? 'conectado' : acesso.expirou ? 'sem resposta em 90 s' : 'acesso negado ou sem rede',
      'Confira se você está conectado à rede do Inteli, se entrou no GitLab pelo navegador e se foi adicionado ao projeto do grupo. Se pediu login, use o usuário e um token de acesso do GitLab (ver o guia de setup).',
    );
  }
}

// Relatório
console.log('Verificação do ambiente do hackathon\n');
for (const r of resultados) {
  console.log(`${r.ok ? '✅' : '❌'} ${r.item}: ${r.detalhe}`);
  if (!r.ok) console.log(`   Como resolver: ${r.comoResolver}`);
}

const falhas = resultados.filter((r) => !r.ok).length;
console.log('');
if (falhas === 0) {
  console.log('Tudo pronto. Tire um print desta tela para o Checkpoint 0 na Adalove.');
  console.log('Falta só conferir o OpenCode: abra o app, abra esta pasta e mande um "oi".');
} else {
  console.log(`${falhas} item(ns) com ❌. Resolva um de cada vez e rode "npm run check" de novo.`);
  console.log('Se travar, chame um monitor: é para isso que eles estão na sala.');
  process.exitCode = 1;
}
