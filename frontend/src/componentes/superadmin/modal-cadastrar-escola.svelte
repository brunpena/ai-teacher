<script lang="ts">
	import { Aviso, Botao, Campo, Modal } from '#componentes/ui/index.ts';
	import { superadminApi } from '#lib/api/superadmin.ts';
	import { ErroApi } from '#lib/api-client.ts';
	import { storeToast } from '#store/store-toast.svelte.ts';

	/**
	 * Cadastro de escola (UC-06, RF-10): nome, subdomínio e e-mail do primeiro admin.
	 * Os erros de subdomínio (em uso ou reservado) aparecem no próprio campo; os demais,
	 * no topo do formulário. Sucesso: toast e `onCadastrada`, para a página recarregar a lista.
	 */
	let {
		aberto = $bindable(false),
		onCadastrada = undefined
	}: { aberto?: boolean; onCadastrada?: () => void } = $props();

	type Erros = { nome?: string; slug?: string; email?: string };

	/** Mesmo formato que a API confere (subdomínio: minúsculas, números e hífen). */
	const REGEX_SLUG = /^[a-z0-9-]{2,40}$/;
	const REGEX_EMAIL = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
	/** Códigos da API para subdomínio recusado (escola.service: SLUG_EM_USO, SLUG_RESERVADO). */
	const CODIGOS_SLUG = ['SLUG_EM_USO', 'SLUG_RESERVADO'];

	const uid = $props.id();
	let nome = $state('');
	let slug = $state('');
	let email = $state('');
	let erros = $state<Erros>({});
	let avisoGeral = $state<string | null>(null);
	let carregando = $state(false);

	function validar(): Erros {
		const achados: Erros = {};
		if (nome.trim().length < 2) achados.nome = 'Informe o nome da escola.';
		if (!REGEX_SLUG.test(slug.trim().toLowerCase())) {
			achados.slug = 'Use de 2 a 40 letras minúsculas, números ou hífen. Ex.: alfa';
		}
		if (!REGEX_EMAIL.test(email.trim())) achados.email = 'Informe um e-mail válido.';
		return achados;
	}

	/** Ao fechar sem cadastrar, some com os erros; os valores digitados ficam para a próxima vez. */
	function aoFechar() {
		erros = {};
		avisoGeral = null;
	}

	async function enviar(evento: SubmitEvent) {
		evento.preventDefault();
		avisoGeral = null;

		const locais = validar();
		erros = locais;
		if (Object.keys(locais).length > 0) return;

		carregando = true;
		try {
			const resultado = await superadminApi.cadastrarEscola({
				nome: nome.trim(),
				slug: slug.trim().toLowerCase(),
				email_admin: email.trim().toLowerCase()
			});

			if (resultado.convite_enviado) {
				storeToast.sucesso(`Escola cadastrada. Convite enviado para ${resultado.convite.email}.`);
			} else {
				storeToast.mostrar(
					'info',
					'Escola cadastrada, mas o e-mail do convite não saiu. Ele pode ser reenviado.'
				);
			}

			nome = '';
			slug = '';
			email = '';
			erros = {};
			aberto = false;
			onCadastrada?.();
		} catch (erro) {
			if (erro instanceof ErroApi && erro.codigo && CODIGOS_SLUG.includes(erro.codigo)) {
				erros = { slug: erro.mensagem };
			} else if (erro instanceof ErroApi && erro.status === 422) {
				avisoGeral = 'Confira os dados informados e tente de novo.';
			} else {
				avisoGeral = erro instanceof ErroApi ? erro.mensagem : 'Algo deu errado. Tente de novo.';
			}
		} finally {
			carregando = false;
		}
	}
</script>

<Modal
	bind:aberto
	onfechar={aoFechar}
	titulo="Cadastrar escola"
	descricao="Cria a escola e envia o convite para o primeiro admin."
>
	<form id="{uid}-form" class="flex flex-col gap-5" novalidate onsubmit={enviar}>
		{#if avisoGeral}
			<Aviso>{avisoGeral}</Aviso>
		{/if}

		<Campo
			id="{uid}-nome"
			name="nome"
			rotulo="Nome da escola"
			bind:value={nome}
			erro={erros.nome ?? null}
			autocomplete="organization"
			maxlength={120}
			placeholder="Ex.: Escola Alfa"
		/>

		<div class="flex flex-col gap-1.5">
			<Campo
				id="{uid}-slug"
				name="slug"
				rotulo="Subdomínio"
				bind:value={slug}
				erro={erros.slug ?? null}
				aria-describedby={erros.slug ? `${uid}-slug-erro` : `${uid}-slug-dica`}
				autocapitalize="off"
				autocomplete="off"
				autocorrect="off"
				spellcheck={false}
				maxlength={40}
				placeholder="Ex.: alfa"
			/>
			{#if !erros.slug}
				<p id="{uid}-slug-dica" class="text-xs text-ink-2">
					Letras minúsculas, números e hífen. Vira o endereço da escola.
				</p>
			{/if}
		</div>

		<Campo
			id="{uid}-email"
			name="email"
			rotulo="E-mail do primeiro admin"
			type="email"
			bind:value={email}
			erro={erros.email ?? null}
			autocomplete="off"
			autocapitalize="off"
			spellcheck={false}
			placeholder="admin@escola.edu.br"
		/>
	</form>

	{#snippet rodape()}
		<Botao
			variante="ghost"
			class="max-sm:flex-1"
			onclick={() => (aberto = false)}
			disabled={carregando}
		>
			Cancelar
		</Botao>
		<Botao type="submit" form="{uid}-form" class="max-sm:flex-1" {carregando}>Cadastrar</Botao>
	{/snippet}
</Modal>
