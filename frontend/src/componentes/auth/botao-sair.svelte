<script lang="ts">
	import { Icone } from '#componentes/ui/index.ts';
	import { limparCache } from '#lib/cache-sessao.ts';

	// Sair (UC-05): POST para /sair, que revoga a sessão na API e apaga os cookies.
	// O cache de leituras do navegador sai junto, antes mesmo da resposta.
</script>

<form method="POST" action="/sair" onsubmit={limparCache}>
	<button
		type="submit"
		class="inline-flex h-11 items-center gap-2 rounded-full px-4 text-sm font-medium text-ink-2 transition-colors duration-150 ease-out hover:bg-muted hover:text-ink focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-card focus-visible:outline-none"
	>
		<Icone nome="sair" tamanho={18} />
		Sair
	</button>
</form>
