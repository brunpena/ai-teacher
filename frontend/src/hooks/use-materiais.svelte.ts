import { ErroApi } from '#lib/api-client.ts';
import { materiaisApi } from '#lib/api/materiais.ts';
import { chavesCache, gravarCache } from '#lib/cache-sessao.ts';
import { DESTINOS, calcularSha256, estaNoDestino, tipoDoArquivo } from '#lib/materiais.ts';
import { storeToast } from '#store/store-toast.svelte.ts';
import type {
	Destino,
	Destinos,
	Material,
	MaterialAtualizar,
	TipoMaterial,
	UploadUrl
} from '#tipos/materiais.ts';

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
	/** O mesmo arquivo já está no acervo (UC-13): dá para usar o que existe nesta aba. */
	duplicado: { materialId: string; titulo: string } | null;
}

/** `dados` do erro MATERIAL_DUPLICADO: o material que já tem o mesmo arquivo. */
function lerDuplicado(erro: unknown): EnvioEmAndamento['duplicado'] {
	if (!(erro instanceof ErroApi) || erro.codigo !== 'MATERIAL_DUPLICADO') return null;
	const dados = erro.dados as { material_id?: unknown; titulo?: unknown } | null;
	if (typeof dados?.material_id !== 'string') return null;
	return {
		materialId: dados.material_id,
		titulo: typeof dados.titulo === 'string' ? dados.titulo : ''
	};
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
 * Acervo de uma disciplina vista de uma aba (UC-13, UC-14, UC-25, RF-21 a RF-23, RF-46):
 * lista, envio com progresso, acompanhamento do status, destinos e remoção. `destino` é a
 * aba aberta: `doDestino` são os arquivos dela e `foraDoDestino`, os que podem ser trazidos.
 * Chame durante a inicialização do componente: o polling roda num `$effect` e para sozinho
 * quando tudo está pronto/com erro ou ao sair da página.
 *
 * Cada mudança da lista vai para o cache da sessão (`lib/acervo.ts`), então as outras abas
 * abrem com ela sem chamar a API. Com `falhou` (a carga inicial não veio), o cache só é
 * gravado depois que uma consulta trouxer a lista completa.
 */
export function useMateriais(
	disciplinaId: string,
	iniciais: Material[],
	destino: Destino = 'tutor',
	falhou = false
) {
	let materiais = $state<Material[]>(iniciais);
	let listaCompleta = !falhou;
	let envios = $state<EnvioEmAndamento[]>([]);
	let paraRemover = $state<Material | null>(null);
	let removendo = $state(false);
	let proximaChave = 1;

	const campo = DESTINOS[destino].campo;
	const doDestino = $derived(materiais.filter((m) => estaNoDestino(m, destino)));
	const foraDoDestino = $derived(materiais.filter((m) => !estaNoDestino(m, destino)));
	const emProcessamento = $derived(
		materiais.some((m) => m.no_tutor && (m.status === 'pendente' || m.status === 'processando'))
	);
	// RN-10: só material ligado ao tutor e pronto libera o tutor
	const temPronto = $derived(materiais.some((m) => m.no_tutor && m.status === 'pronto'));

	async function atualizar() {
		try {
			materiais = await materiaisApi.listar(disciplinaId);
			listaCompleta = true;
		} catch {
			// Falha de rede no polling: tenta de novo no próximo ciclo, sem incomodar.
		}
	}

	$effect(() => {
		const atual = $state.snapshot(materiais);
		if (listaCompleta) gravarCache(chavesCache.acervo(disciplinaId), atual);
	});

	$effect(() => {
		if (!emProcessamento) return;
		const id = setInterval(() => void atualizar(), INTERVALO_POLLING_MS);
		return () => clearInterval(id);
	});

	function atualizarEnvio(chave: number, parcial: Partial<EnvioEmAndamento>) {
		envios = envios.map((e) => (e.chave === chave ? { ...e, ...parcial } : e));
	}

	function substituir(material: Material) {
		materiais = materiais.map((m) => (m.id === material.id ? material : m));
	}

	async function enviarUm(arquivo: File, tipo: TipoMaterial, destinos: Destinos) {
		const chave = proximaChave++;
		envios = [
			...envios,
			{
				chave,
				nome: arquivo.name,
				tamanho: arquivo.size,
				progresso: 0,
				etapa: 'preparando',
				erro: null,
				duplicado: null
			}
		];
		try {
			const sha256 = await calcularSha256(arquivo);
			const upload = await materiaisApi.gerarUploadUrl(disciplinaId, {
				nome_arquivo: arquivo.name,
				tipo,
				tamanho_bytes: arquivo.size,
				content_type: tipoDoArquivo(arquivo),
				sha256
			});
			atualizarEnvio(chave, { etapa: 'enviando' });
			await enviarAoStorage(upload, arquivo, (p) => atualizarEnvio(chave, { progresso: p }));
			atualizarEnvio(chave, { etapa: 'registrando', progresso: 100 });
			const material = await materiaisApi.criar(disciplinaId, {
				material_id: upload.material_id,
				tipo,
				nome_arquivo: arquivo.name,
				sha256,
				...destinos
			});
			materiais = [material, ...materiais.filter((m) => m.id !== material.id)];
			envios = envios.filter((e) => e.chave !== chave);
			storeToast.sucesso(
				material.no_tutor
					? `"${arquivo.name}" enviado. O tutor está lendo o arquivo.`
					: `"${arquivo.name}" enviado.`
			);
		} catch (erro) {
			atualizarEnvio(chave, {
				etapa: 'erro',
				erro: erro instanceof Error ? erro.message : 'Não foi possível enviar o arquivo.',
				duplicado: lerDuplicado(erro)
			});
		}
	}

	/** Envia em sequência, para não competir pela banda nem pelo limite de arquivos. */
	async function enviar(arquivos: File[], tipo: TipoMaterial, destinos: Destinos) {
		for (const arquivo of arquivos) await enviarUm(arquivo, tipo, destinos);
	}

	/**
	 * UC-25: muda onde o arquivo aparece (ou título e tipo). Ligar ao tutor recomeça o
	 * processamento; desligar tira os trechos das respostas na hora. Devolve se deu certo.
	 */
	async function mudarDestinos(material: Material, dados: MaterialAtualizar): Promise<boolean> {
		try {
			const atualizado = await materiaisApi.atualizar(disciplinaId, material.id, dados);
			substituir(atualizado);
			return true;
		} catch (erro) {
			storeToast.erro(mensagemDe(erro));
			return false;
		}
	}

	/** Traz para esta aba arquivos que já estão no acervo, sem enviar de novo. */
	async function trazerParaEstaAba(ids: string[]): Promise<void> {
		let trazidos = 0;
		for (const id of ids) {
			const material = materiais.find((m) => m.id === id);
			if (material && (await mudarDestinos(material, { [campo]: true }))) trazidos++;
		}
		if (trazidos) {
			storeToast.sucesso(
				trazidos === 1
					? `1 arquivo adicionado a ${DESTINOS[destino].rotulo}.`
					: `${trazidos} arquivos adicionados a ${DESTINOS[destino].rotulo}.`
			);
		}
	}

	/** Arquivo repetido no envio: usa o que já existe nesta aba em vez de enviar de novo. */
	async function usarExistente(chave: number): Promise<void> {
		const envio = envios.find((e) => e.chave === chave);
		const material = envio?.duplicado
			? materiais.find((m) => m.id === envio.duplicado?.materialId)
			: undefined;
		if (!envio || !material) return;
		if (await mudarDestinos(material, { [campo]: true })) {
			envios = envios.filter((e) => e.chave !== chave);
			storeToast.sucesso(`"${material.titulo}" agora aparece em ${DESTINOS[destino].rotulo}.`);
		}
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
			storeToast.sucesso(`"${alvo.titulo}" removido do acervo.`);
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
		get doDestino() {
			return doDestino;
		},
		get foraDoDestino() {
			return foraDoDestino;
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
		mudarDestinos,
		trazerParaEstaAba,
		usarExistente,
		descartarEnvio,
		pedirRemocao,
		cancelarRemocao,
		confirmarRemocao
	};
}
