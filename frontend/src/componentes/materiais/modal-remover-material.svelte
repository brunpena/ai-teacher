<script lang="ts">
	import { ModalConfirmacao } from '#componentes/ui/index.ts';
	import type { Material } from '#tipos/materiais.ts';

	/** Confirmação de remoção (RF-23): explica que os trechos somem das respostas do tutor. */
	let {
		material,
		removendo = false,
		onconfirmar,
		oncancelar
	}: {
		material: Material | null;
		removendo?: boolean;
		onconfirmar: () => void;
		oncancelar: () => void;
	} = $props();

	let aberto = $derived(material !== null);
</script>

<ModalConfirmacao
	bind:aberto
	titulo="Remover arquivo?"
	descricao={material ? `"${material.titulo}" sai do acervo da disciplina.` : null}
	onfechar={oncancelar}
	rotuloConfirmar="Remover arquivo"
	carregando={removendo}
	{onconfirmar}
>
	O arquivo some de todas as abas (tutor, listas, acompanhamento e provas antigas) e o tutor deixa
	de usá-lo nas respostas. Para tirar só desta aba, use "Onde aparece". Respostas já dadas aos
	alunos continuam no histórico. Essa ação não pode ser desfeita.
</ModalConfirmacao>
