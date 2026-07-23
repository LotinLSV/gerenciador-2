document.addEventListener('DOMContentLoaded', () => {
  const header = document.querySelector('[data-header]');
  const footer = document.querySelector('[data-footer]');

  if (header) {
    header.innerHTML = `
      <header style="display:flex; justify-content:space-between; align-items:center; padding:16px 24px; background:#1f2937; color:white;">
        <div><strong>Gerenciador</strong></div>
        <nav style="display:flex; gap:12px;">
          <a href="/" style="color:white; text-decoration:none;">Home</a>
          <a href="/about" style="color:white; text-decoration:none;">Sobre</a>
          <a href="/login" style="color:white; text-decoration:none;">Login</a>
          <a href="/register" style="color:white; text-decoration:none;">Registrar</a>
        </nav>
      </header>
    `;
  }

  if (footer) {
    footer.innerHTML = `
      <footer style="padding:16px 24px; background:#111827; color:#d1d5db; text-align:center; margin-top:24px;">
        © 2026 Gerenciador - Todos os direitos reservados.
      </footer>
    `;
  }
});
