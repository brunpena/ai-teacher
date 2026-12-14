<script lang="ts">
	import BotaoSair from '#componentes/auth/botao-sair.svelte';
	import ConviteIndisponivel from '#componentes/auth/convite-indisponivel.svelte';
	import MarcaAivo from '#componentes/auth/marca-aivo.svelte';
	import PainelMarca from '#componentes/auth/painel-marca.svelte';
	import {
		AlternarTema,
		Aviso,
		Botao,
		BotaoIcone,
		CaixaMarcacao,
		Campo
	} from '#componentes/ui/index.ts';

	// Componentes base e de acesso num tema. Usado na rota /design.
	let { titulo, escuro = false }: { titulo: string; escuro?: boolean } = $props();
</script>

<section
	class={[
		'flex flex-col gap-6 rounded-card border border-line bg-card p-6 shadow-card',
		escuro ? 'dark' : 'light'
	]}
>
	<h2 class="font-display text-xl font-bold text-ink">{titulo}</h2>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Botões</p>
		<div class="flex flex-wrap items-center gap-3">
			<Botao seta>Primário</Botao>
			<Botao variante="secundario">Secundário</Botao>
			<Botao variante="ghost">Ghost</Botao>
			<Botao carregando>Entrando…</Botao>
			<Botao href="/login" variante="secundario">Como link</Botao>
			<BotaoIcone icone="olho" rotulo="Ícone-botão" />
			<AlternarTema />
			<BotaoSair />
		</div>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Campos e avisos</p>
		<div class="grid gap-4 sm:grid-cols-2">
			<Campo id="demo-email-{escuro}" rotulo="E-mail" placeholder="voce@escola.edu.br" />
			<Campo id="demo-senha-{escuro}" rotulo="Senha" type="password" value="segredo" />
			<Campo
				id="demo-erro-{escuro}"
				rotulo="Com erro"
				value="email-invalido"
				erro="Informe um e-mail válido."
			/>
			<CaixaMarcacao id="demo-termos-{escuro}">Li e aceito o termo de uso da plataforma.</CaixaMarcacao>
			<CaixaMarcacao id="demo-termos-erro-{escuro}" erro="Aceite o termo de uso para continuar.">
				Li e aceito o termo de uso da plataforma.
			</CaixaMarcacao>
		</div>
		<Aviso>E-mail ou senha incorretos.</Aviso>
		<Aviso tipo="info">O tutor fica visível aos alunos quando houver um material pronto.</Aviso>
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Acesso</p>
		<MarcaAivo />
		<PainelMarca class="min-h-[420px]" />
	</div>

	<div class="flex flex-col gap-3">
		<p class="text-xs font-medium tracking-wide text-ink-3 uppercase">Convite indisponível</p>
		<div class="rounded-card border border-line bg-card p-6">
			<ConviteIndisponivel
				titulo="Este convite venceu"
				descricao="O prazo para aceitar o convite acabou."
			/>
		</div>
	</div>
</section>
