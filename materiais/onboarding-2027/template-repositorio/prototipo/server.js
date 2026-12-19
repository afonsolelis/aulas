// Servidor mínimo do protótipo, feito só com o Node.js (sem dependências).
// Uso: npm run dev
// Ele serve os arquivos da pasta prototipo/public e abre o navegador.
// Para não abrir o navegador sozinho: NO_OPEN=1 npm run dev

const http = require('http');
const fs = require('fs');
const path = require('path');
const { exec } = require('child_process');

const PASTA = path.join(__dirname, 'public');
const PORTA_INICIAL = Number(process.env.PORT) || 3000;

const TIPOS = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.ico': 'image/x-icon',
};

function responder(req, res) {
  const caminho = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
  const arquivo = path.normalize(path.join(PASTA, caminho === '/' ? 'index.html' : caminho));
  if (!arquivo.startsWith(PASTA)) {
    res.writeHead(403).end('Acesso negado');
    return;
  }
  fs.readFile(arquivo, (erro, conteudo) => {
    if (erro) {
      res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }).end('Página não encontrada');
      return;
    }
    res.writeHead(200, { 'Content-Type': TIPOS[path.extname(arquivo)] || 'application/octet-stream' });
    res.end(conteudo);
  });
}

function abrirNavegador(url) {
  if (process.env.NO_OPEN) return;
  const comando =
    process.platform === 'win32' ? `start "" "${url}"`
      : process.platform === 'darwin' ? `open "${url}"`
        : `xdg-open "${url}"`;
  exec(comando, () => {});
}

function iniciar(porta, tentativas = 10) {
  const servidor = http.createServer(responder);
  servidor.once('error', (erro) => {
    if (erro.code === 'EADDRINUSE' && tentativas > 0) {
      console.log(`A porta ${porta} está ocupada, tentando a ${porta + 1}...`);
      iniciar(porta + 1, tentativas - 1);
    } else {
      console.error('Não foi possível iniciar o servidor:', erro.message);
      process.exitCode = 1;
    }
  });
  servidor.listen(porta, () => {
    const url = `http://localhost:${porta}`;
    console.log(`Protótipo rodando em ${url}`);
    console.log('Para parar, aperte Ctrl+C neste terminal.');
    abrirNavegador(url);
  });
}

iniciar(PORTA_INICIAL);
