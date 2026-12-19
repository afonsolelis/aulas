// Exemplo mínimo: um mural de combinados salvo no localStorage do navegador.
// Os dados ficam só neste computador. Não guarde aqui dados pessoais de ninguém.

const CHAVE = 'mural-combinados';
const form = document.getElementById('form-combinado');
const campo = document.getElementById('texto');
const lista = document.getElementById('lista');

function carregar() {
  try {
    return JSON.parse(localStorage.getItem(CHAVE)) || [];
  } catch {
    return [];
  }
}

function salvar(combinados) {
  localStorage.setItem(CHAVE, JSON.stringify(combinados));
}

function desenhar() {
  const combinados = carregar();
  lista.innerHTML = '';
  if (combinados.length === 0) {
    const vazio = document.createElement('li');
    vazio.textContent = 'Nenhum combinado ainda.';
    lista.appendChild(vazio);
    return;
  }
  combinados.forEach((texto, indice) => {
    const item = document.createElement('li');
    item.textContent = texto;
    const remover = document.createElement('button');
    remover.type = 'button';
    remover.textContent = 'remover';
    remover.addEventListener('click', () => {
      const atual = carregar();
      atual.splice(indice, 1);
      salvar(atual);
      desenhar();
    });
    item.appendChild(remover);
    lista.appendChild(item);
  });
}

form.addEventListener('submit', (evento) => {
  evento.preventDefault();
  const texto = campo.value.trim();
  if (!texto) return;
  salvar([...carregar(), texto]);
  campo.value = '';
  desenhar();
});

desenhar();
