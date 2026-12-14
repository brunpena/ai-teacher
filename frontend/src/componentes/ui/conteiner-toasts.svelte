<script lang="ts">
	import { storeToast } from '#store/store-toast.svelte.ts';
	import Toast from './toast.svelte';

	// Lista os toasts do `storeToast`. Montado uma vez no AppShell.
</script>

<div
	class="pointer-events-none fixed inset-x-3 bottom-24 z-50 flex flex-col items-center gap-2 md:inset-x-auto md:right-6 md:bottom-6 md:items-end"
>
	{#each storeToast.itens as item (item.id)}
		<Toast tipo={item.tipo} mensagem={item.mensagem} onfechar={() => storeToast.fechar(item.id)} />
	{/each}
</div>
