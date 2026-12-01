// Inicia a aplicação quando a página termina de carregar.
(function () {
  'use strict';
  function iniciar() {
    window.F2.app = window.F2.tela.criarApp(document, window);
    window.F2.app.iniciar();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
