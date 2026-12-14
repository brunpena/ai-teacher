import { ErroApi } from '#lib/api-client.ts';
import { materiaisApi } from '#lib/api/materiais.ts';
import { calcularSha256 } from '#lib/materiais.ts';
import { storeToast } from '#store/store-toast.svelte.ts';
import type { Material, TipoMaterial, UploadUrl } from '#tipos/materiais.ts';

/** Intervalo de consulta enquanto houver material na fila ou sendo processado. */
const INTERVALO_POLLING_MS = 4000;

export interface EnvioEmAndamento {
	chave: number;
	nome: string;
	tamanho: number;
	/** 0 a 100 */
	progresso: number;
	etapa: 'preparando' | 'enviando' | 'registrando' | 'erro';
	erro: string | null;
}

function mensagemDe(erro: unknown): string {
	return erro instanceof ErroApi ? erro.mensagem : 'Algo deu errado. Tente de novo.';
}

/** PUT direto no storage (URL pré-assinada), com progresso por XHR. */
function enviarAoStorage(
	upload: UploadUrl,
	arquivo: File,
	aoProgredir: (porcentagem: number) => void
): Promise<void> {
	return new Promise((resolver, rejeitar) => {
		const xhr = new XMLHttpRequest();
		xhr.open(upload.metodo, upload.url);
		for (const [nome, valor] of Object.entries(upload.headers)) xhr.setRequestHeader(nome, valor);
		xhr.upload.onprogress = (e) => {
			if (e.lengthComputable) aoProgredir(Math.round((e.loaded / e.total) * 100));
		};
		xhr.onload = () =>
			xhr.status >= 200 && xhr.status < 300
				? resolver()
				: rejeitar(new Error('O armazenamento recusou o arquivo. Tente de novo.'));
		xhr.onerror = () =>
			rejeitar(
				new Error('A conexão caiu durante o envio. Verifique sua internet e tente de novo.')
			);
		xhr.send(arquivo);
	});
}

/**
 * Materiais de uma disciplina (UC-13, UC-14, RF-21 a RF-23): lista, envio com progresso,
 * acompanhamento do status e remoção. Chame durante a inicialização do componente: o
 * polling roda num `$effect` e para sozinho quando tudo está pronto/com erro ou ao sair da página.
 */
export function useMateriais(disciplinaId: string, iniciais: Material[]) {
	let materiais = $state<Material[]>(iniciais);
	let envios = $state<EnvioEmAndamento[]>([]);
	let paraRemover = $state<Material | null>(null);
	let removendo = $state(false);
	let proximaChave = 1;

	const emProcessamento = $derived(
		materiais.some((m) => m.status === 'pendente' || m.status === 'processando')
	);
	const temPronto = $derived(materiais.some((m) => m.status === 'pronto'));

	async function atualizar() {
		try {
			materiais = await materiaisApi.listar(disciplinaId);
		} catch {
			// Falha de rede no polling: tenta de novo no próximo ciclo, sem incomodar.
		}
	}

	$effect(() => {
		if (!emProcessamento) return;
		const id = setInterval(() => void atualizar(), INTERVALO_POLLING_MS);
		return () => clearInterval(id);
	});

	function atualizarEnvio(chave: number, parcial: Partial<EnvioEmAndamento>) {
		envios = envios.map((e) => (e.chave === chave ? { ...e, ...parcial } : e));
	}

	async function enviarUm(arquivo: File, tipo: TipoMaterial) {
		const chave = proximaChave++;
		envios = [
			...envios,
			{
				chave,
				nome: arquivo.name,
				tamanho: arquivo.size,
				progresso: 0,
				etapa: 'preparando',
				erro: null
			}
		];
		try {
			const sha256 = await calcularSha256(arquivo);
			const upload = await materiaisApi.gerarUploadUrl(disciplinaId, {
				nome_arquivo: arquivo.name,
				tipo,
				tamanho_bytes: arquivo.size,
				content_type: arquivo.type || 'application/octet-stream',
				sha256
			});
			atualizarEnvio(chave, { etapa: 'enviando' });
			await enviarAoStorage(upload, arquivo, (p) => atualizarEnvio(chave, { progresso: p }));
			atualizarEnvio(chave, { etapa: 'registrando', progresso: 100 });
			const material = await materiaisApi.criar(disciplinaId, {
				material_id: upload.material_id,
				tipo,
				nome_arquivo: arquivo.name,
				sha256
			});
			materiais = [material, ...materiais.filter((m) => m.id !== material.id)];
			envios = envios.filter((e) => e.chave !== chave);
			storeToast.sucesso(`"${arquivo.name}" enviado. O processamento começou.`);
		} catch (erro) {
			atualizarEnvio(chave, {
				etapa: 'erro',
				erro: erro instanceof Error ? erro.message : 'Não foi possível enviar o arquivo.'
			});
		}
	}

	/** Envia em sequência, para não competir pela banda nem pelo limite de arquivos. */
	async function enviar(arquivos: File[], tipo: TipoMaterial) {
		for (const arquivo of arquivos) await enviarUm(arquivo, tipo);
	}

	function descartarEnvio(chave: number) {
		envios = envios.filter((e) => e.chave !== chave);
	}

	function pedirRemocao(material: Material) {
		paraRemover = material;
	}

	function cancelarRemocao() {
		paraRemover = null;
	}

	async function confirmarRemocao() {
		const alvo = paraRemover;
		if (!alvo) return;
		removendo = true;
		try {
			await materiaisApi.remover(disciplinaId, alvo.id);
			materiais = materiais.filter((m) => m.id !== alvo.id);
			storeToast.sucesso(`"${alvo.titulo}" removido. Os trechos saíram das respostas.`);
			paraRemover = null;
		} catch (erro) {
			storeToast.erro(mensagemDe(erro));
		} finally {
			removendo = false;
		}
	}

	return {
		get materiais() {
			return materiais;
		},
		get envios() {
			return envios;
		},
		get emProcessamento() {
			return emProcessamento;
		},
		get temPronto() {
			return temPronto;
		},
		get paraRemover() {
			return paraRemover;
		},
		get removendo() {
			return removendo;
		},
		enviar,
		descartarEnvio,
		pedirRemocao,
		cancelarRemocao,
		confirmarRemocao
	};
}
