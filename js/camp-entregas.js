/*
 * Entrega dos trabalhos do Inteli Camp: o que a página do participante
 * (pages/inteli-camp/entrega.html) e a do professor (entrega-professor.html)
 * têm em comum. Fala com as funções camp_* de supabase/camp-entregas.sql
 * pelo cliente de js/api_aulas.js.
 *
 * Os arquivos trafegam em partes de 1 MiB, em base64, uma chamada por parte:
 * o banco é o único armazenamento do projeto e o PostgREST só troca JSON.
 */
(function () {
  const PARTE = 1048576;
  const LIMITE = 100 * PARTE;
  const params = new URLSearchParams(location.search);
  const EDICAO = params.get('edicao') || 'inteli-camp-2027-01';
  const db = window.aulasApi.cliente();

  const rpc = (fn, args) => db.rpc(fn, args);

  // Chamada que precisa dar certo: repete em falha de rede e lança o erro
  // devolvido pela função ({ ok: false, erro }).
  async function chamar(fn, args, tentativas) {
    let ultimo = 'Sem conexão com o servidor.';
    for (let i = 0; i < (tentativas || 1); i++) {
      const { data, error } = await rpc(fn, args);
      if (!error && data && data.ok) return data;
      if (!error && data && !data.ok) {
        const e = new Error(data.erro || 'Falha na operação.');
        e.sessao = data.sessao;
        throw e;
      }
      ultimo = (error && error.message) || ultimo;
      await new Promise((r) => setTimeout(r, 800 * (i + 1)));
    }
    throw new Error(ultimo);
  }

  function tamanho(bytes) {
    if (bytes >= PARTE) return (bytes / PARTE).toFixed(1).replace('.', ',') + ' MB';
    return Math.max(1, Math.round(bytes / 1024)) + ' kB';
  }

  function quando(iso) {
    if (!iso) return '';
    return new Date(iso).toLocaleString('pt-BR', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
  }

  // Monta elementos sem innerHTML: nomes de pessoas e de arquivos vêm de fora.
  function el(tag, attrs, ...filhos) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v === false || v == null) continue;
      if (k.startsWith('on')) n.addEventListener(k.slice(2), v);
      else if (k === 'class') n.className = v;
      else if (v === true) n.setAttribute(k, '');
      else n.setAttribute(k, v);
    }
    for (const f of filhos.flat()) if (f != null && f !== false) n.append(f);
    return n;
  }

  // Os links fixos apontam para a home geral; com a edição na URL, passam a
  // apontar para a home da edição e a carregar o parâmetro adiante.
  function ajustarLinks() {
    const voltar = document.getElementById('voltar');
    if (voltar && /^inteli-camp-\d{4}-\d{2}$/.test(EDICAO)) voltar.href = '../home-' + EDICAO + '.html';
    for (const id of ['link-professor', 'link-entrega']) {
      const a = document.getElementById(id);
      if (a) a.href = a.getAttribute('href') + '?edicao=' + encodeURIComponent(EDICAO);
    }
  }

  function paraBase64(buffer) {
    const b = new Uint8Array(buffer);
    let s = '';
    for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode.apply(null, b.subarray(i, i + 0x8000));
    return btoa(s);
  }

  function deBase64(texto) {
    const s = atob(texto);
    const b = new Uint8Array(s.length);
    for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i);
    return b;
  }

  // Executa as tarefas com no máximo `limite` em andamento.
  async function emParalelo(total, limite, tarefa) {
    let proxima = 0;
    const operario = async () => { while (proxima < total) await tarefa(proxima++); };
    await Promise.all(Array.from({ length: Math.min(limite, total) }, operario));
  }

  async function enviarArquivo({ grupo, tipo, por, arquivo }, progresso) {
    if (arquivo.size < 1) throw new Error('o arquivo está vazio.');
    if (arquivo.size > LIMITE) throw new Error('o arquivo passa de 100 MB.');
    const partes = Math.ceil(arquivo.size / PARTE);
    const { id } = await chamar('camp_upload_iniciar', {
      p_edicao: EDICAO, p_grupo: grupo, p_tipo: tipo, p_nome: arquivo.name,
      p_mime: arquivo.type || '', p_tamanho: arquivo.size, p_partes: partes, p_por: por,
    }, 2);
    let feitas = 0;
    progresso(0);
    await emParalelo(partes, 3, async (n) => {
      const pedaco = await arquivo.slice(n * PARTE, (n + 1) * PARTE).arrayBuffer();
      await chamar('camp_upload_parte', { p_id: id, p_n: n, p_dados: paraBase64(pedaco) }, 4);
      progresso(Math.round((++feitas / partes) * 100));
    });
    await chamar('camp_upload_concluir', { p_id: id }, 3);
  }

  async function baixarArquivo(sessao, arq, progresso) {
    const pedacos = new Array(arq.partes);
    await emParalelo(arq.partes, 3, async (n) => {
      const r = await chamar('camp_prof_parte', { p_edicao: EDICAO, p_sessao: sessao, p_arquivo: arq.id, p_n: n }, 4);
      pedacos[n] = deBase64(r.dados);
      if (progresso) progresso(pedacos[n].length);
    });
    return new Blob(pedacos, { type: arq.mime || 'application/octet-stream' });
  }

  function salvar(blob, nome) {
    const a = el('a', { href: URL.createObjectURL(blob), download: nome });
    document.body.append(a);
    a.click();
    setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 2000);
  }

  window.campEntregas = { EDICAO, rpc, chamar, tamanho, quando, el, ajustarLinks, enviarArquivo, baixarArquivo, salvar };
})();
