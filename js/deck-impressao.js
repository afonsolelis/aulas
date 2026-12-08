/**
 * Impressão de decks com cenas em passos.
 *
 * Nos decks em que os elementos `.passo` entram um a um, o slide guarda o passo
 * atual em `data-estado` e só recebem a classe `visivel` os passos já percorridos.
 * Na impressão todos os slides vão para o papel, inclusive os que não foram
 * percorridos na tela, e as figuras montadas por passos sairiam em branco.
 *
 * Este script leva cada slide ao último passo no momento da impressão e devolve
 * o deck ao estado em que estava quando ela termina. A classe `imprimindo` no
 * elemento raiz suspende as transições, para que o navegador não fotografe o
 * início de uma transição de opacidade.
 */
(function () {
  'use strict';

  let guardado = null;

  const numero = (el) => Number(el.dataset.passo) || 0;

  function levarAoFim() {
    if (guardado) return;
    document.documentElement.classList.add('imprimindo');
    guardado = Array.from(document.querySelectorAll('.slide')).map((slide) => {
      const passos = Array.from(slide.querySelectorAll('.passo'));
      const registro = {
        slide,
        estado: slide.dataset.estado,
        visiveis: passos.filter((el) => el.classList.contains('visivel')),
        passos
      };
      if (passos.length) {
        slide.dataset.estado = Math.max(0, ...passos.map(numero));
        passos.forEach((el) => el.classList.add('visivel'));
      }
      return registro;
    });
  }

  function devolver() {
    if (!guardado) return;
    guardado.forEach(({ slide, estado, visiveis, passos }) => {
      if (!passos.length) return;
      if (estado === undefined) delete slide.dataset.estado; else slide.dataset.estado = estado;
      passos.forEach((el) => el.classList.toggle('visivel', visiveis.includes(el)));
    });
    guardado = null;
    document.documentElement.classList.remove('imprimindo');
  }

  window.addEventListener('beforeprint', levarAoFim);
  window.addEventListener('afterprint', devolver);
})();
