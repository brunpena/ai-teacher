import { ErroApi, MENSAGEM_REDE, erroDaResposta, mensagemDoErro } from '#lib/api-client.ts';
import { chatApi } from '#lib/api/chat.ts';
import { chavesCache, gravarCache, invalidarCache, lerComCache } from '#lib/cache-sessao.ts';
import type {
	Conversa,
	EventoErro,
	EventoFim,
	EventoFontes,
	EventoInicio,
	EventoSubstituir,
	EventoToken,
	Mensagem
} from '#tipos/index.ts';

/**
 * Chat com o tutor (UC-18 a UC-21) e área de teste do professor (UC-15, `teste: true`).
 *
 * Enviar e tentar de novo são POST que respondem em SSE, então o stream é lido com
 * `fetch` + `ReadableStream` (o EventSource só faz GET). Eventos do backend
 * (`backend/app/modules/chat/controller.py`): `inicio`, `token`, `substituir`, `fontes`, `fim`
 * e `erro`.
 * Recusas antes do stream (limite diário, disciplina arquivada...) chegam como JSON de erro.
 *
 * A lista de conversas e as mensagens de cada conversa ficam no cache da sessão
 * (`lib/cache-sessao.ts`): voltar ao chat ou reabrir uma conversa não chama a API de novo.
 * O que muda aqui (pergunta, resposta, avaliação, conversa nova) é gravado no cache.
 */

export type StatusMensagem = 'pronta' | 'gerando' | 'falhou';

/** Mensagem na tela: a da API mais o estado local do stream. */
export interface MensagemChat extends Mensagem {
	/** Chave estável para o `{#each}` (o `id` só chega com o evento `inicio`/`fim`). */
	chave: string;
	status: StatusMensagem;
}

/** Limite diário atingido (RF-35, RN-07). A mensagem do backend já diz quando ele volta. */
export interface LimiteAtingido {
	mensagem: string;
	voltaEm: string | null;
}

const MENSAGEM_CANCELADA = 'Você interrompeu a resposta. Sua pergunta ficou salva.';
const MENSAGEM_ENVIO_CANCELADO = 'Envio cancelado.';
const MENSAGEM_STREAM_INTERROMPIDO =
	'A conexão caiu antes de a resposta terminar. Sua pergunta ficou salva: tente de novo.';

// Só lê a data atual (não guarda estado reativo)
const agoraIso = () => new Date().toISOString();

let sequencia = 0;
const novaChave = () => `local-${++sequencia}`;

function daApi(mensagem: Mensagem): MensagemChat {
	return { ...mensagem, chave: `m-${mensagem.id}`, status: 'pronta' };
}

/** Lê um corpo SSE e chama `aoEvento` para cada bloco `event:`/`data:` completo. */
async function lerEventos(
	corpo: ReadableStream<Uint8Array>,
	aoEvento: (nome: string, dados: unknown) => void
): Promise<void> {
	const leitor = corpo.getReader();
	const decodificador = new TextDecoder();
	let pendente = '';

	const processar = (bloco: string) => {
		let nome = 'message';
		const dados: string[] = [];
		for (const linha of bloco.split('\n')) {
			if (linha.startsWith('event:')) nome = linha.slice(6).trim();
			else if (linha.startsWith('data:')) dados.push(linha.slice(5).replace(/^ /, ''));
		}
		if (!dados.length) return;
		try {
			aoEvento(nome, JSON.parse(dados.join('\n')));
		} catch {
			// Bloco malformado: ignora e segue com o próximo
		}
	};

	for (;;) {
		const { value, done } = await leitor.read();
		if (done) break;
		pendente += decodificador.decode(value, { stream: true }).replace(/\r\n?/g, '\n');
		let fim = pendente.indexOf('\n\n');
		while (fim !== -1) {
			processar(pendente.slice(0, fim));
			pendente = pendente.slice(fim + 2);
			fim = pendente.indexOf('\n\n');
		}
	}
	if (pendente.trim()) processar(pendente);
}

/**
 * `materialId`: arquivo aberto ao lado do chat (UC-27). As conversas listadas e criadas
 * ficam ligadas a ele, e o tutor sabe qual lista ou material o aluno está vendo.
 */
export function useChat(opcoes: {
	disciplinaId: string;
	teste?: boolean;
	materialId?: string | null;
}) {
	const { disciplinaId } = opcoes;
	const teste = opcoes.teste ?? false;
	const materialId = opcoes.materialId ?? null;

	let conversas = $state<Conversa[]>([]);
	let conversaAtualId = $state<string | null>(null);
	let mensagens = $state<MensagemChat[]>([]);
	let carregandoConversas = $state(false);
	let carregandoMensagens = $state(false);
	let gerando = $state(false);
	let erro = $state<string | null>(null);
	let limite = $state<LimiteAtingido | null>(null);
	let restantes = $state<number | null>(null);
	let anunciado = $state('');

	let controlador: AbortController | null = null;
	// Evita que a resposta de uma conversa antiga sobrescreva a que está aberta
	let pedidoMensagens = 0;

	const chaveConversas = chavesCache.conversas(disciplinaId, teste, materialId);

	/** Troca a lista na tela e no cache. */
	function definirConversas(lista: Conversa[]): void {
		conversas = lista;
		gravarCache(chaveConversas, $state.snapshot(lista));
	}

	/** Guarda as mensagens prontas da conversa aberta; a que ainda está chegando fica de fora. */
	function guardarMensagens(conversaId: string): void {
		const prontas = $state.snapshot(mensagens).filter((m) => m.status !== 'gerando');
		gravarCache(chavesCache.mensagens(disciplinaId, conversaId), prontas);
	}

	async function carregarConversas(): Promise<void> {
		carregandoConversas = true;
		try {
			conversas = await lerComCache(chaveConversas, () =>
				chatApi.listarConversas(disciplinaId, teste, materialId)
			);
		} catch (e) {
			erro = mensagemDoErro(e, MENSAGEM_REDE);
		} finally {
			carregandoConversas = false;
		}
	}

	async function abrirConversa(id: string): Promise<void> {
		if (gerando) cancelar();
		conversaAtualId = id;
		erro = null;
		mensagens = [];
		carregandoMensagens = true;
		const pedido = ++pedidoMensagens;
		try {
			const lista = await lerComCache(chavesCache.mensagens(disciplinaId, id), async () =>
				(await chatApi.listarMensagens(disciplinaId, id, teste)).map(daApi)
			);
			// Cópia: a tela altera as mensagens (avaliação, stream) e o cache só muda por gravarCache
			if (pedido === pedidoMensagens) mensagens = structuredClone(lista);
		} catch (e) {
			if (pedido === pedidoMensagens) erro = mensagemDoErro(e, MENSAGEM_REDE);
		} finally {
			if (pedido === pedidoMensagens) carregandoMensagens = false;
		}
	}

	/** Começa uma conversa em branco. Ela só é criada no backend quando a primeira pergunta sai. */
	function novaConversa(): void {
		if (gerando) cancelar();
		pedidoMensagens++;
		conversaAtualId = null;
		mensagens = [];
		erro = null;
		carregandoMensagens = false;
	}

	/** Abre a conversa mais recente (RF-34); sem nenhuma, fica numa conversa em branco. */
	async function iniciar(): Promise<void> {
		await carregarConversas();
		if (conversas.length) await abrirConversa(conversas[0].id);
	}

	/**
	 * Consome o stream de uma resposta. `pergunta` é a mensagem do aluno que está sendo
	 * respondida (o `id` dela chega no `inicio` quando é nova). Não lança: falhas viram `erro`
	 * ou `limite`, e uma pergunta recusada antes de ser salva sai da conversa.
	 */
	async function transmitir(url: string, corpo: unknown, pergunta: MensagemChat): Promise<void> {
		const sinal = (controlador = new AbortController()).signal;
		const conversaDoPedido = conversaAtualId;
		gerando = true;
		erro = null;
		anunciado = '';
		pergunta.pode_tentar_novamente = false;

		mensagens.push({
			id: -1,
			chave: novaChave(),
			autor: 'tutor',
			conteudo: '',
			fontes: [],
			avaliacao: null,
			criado_em: agoraIso(),
			pode_tentar_novamente: false,
			status: 'gerando'
		});
		// O proxy do $state: mexer por ele atualiza a tela
		const resposta = mensagens[mensagens.length - 1];
		let terminou = false;

		const tirar = (mensagem: MensagemChat) => {
			const i = mensagens.indexOf(mensagem);
			if (i !== -1) mensagens.splice(i, 1);
		};
		// Se o aluno trocou de conversa no meio, o aviso não vale para a que está aberta
		const avisar = (texto: string) => {
			if (conversaAtualId === conversaDoPedido) erro = texto;
		};

		try {
			let http: Response;
			try {
				http = await fetch(url, {
					method: 'POST',
					credentials: 'same-origin',
					headers: {
						Accept: 'text/event-stream',
						...(corpo !== undefined ? { 'Content-Type': 'application/json' } : {})
					},
					body: corpo !== undefined ? JSON.stringify(corpo) : undefined,
					signal: sinal
				});
			} catch (e) {
				if (sinal.aborted) throw e;
				throw new ErroApi(0, MENSAGEM_REDE);
			}

			if (!http.ok || !http.body) {
				const texto = await http.text().catch(() => '');
				const falha = erroDaResposta(http.status, texto);
				if (falha.codigo === 'LIMITE_DIARIO') {
					// RF-35: a pergunta não foi aceita; o aviso diz quando o limite volta
					tirar(resposta);
					tirar(pergunta);
					limite = { mensagem: falha.mensagem, voltaEm: lerVoltaEm(texto) };
					restantes = 0;
					return;
				}
				throw falha;
			}

			await lerEventos(http.body, (nome, dados) => {
				switch (nome) {
					case 'inicio': {
						const d = dados as EventoInicio;
						if (pergunta.id < 0) {
							pergunta.id = d.mensagem_id;
						}
						if (typeof d.restantes === 'number') restantes = d.restantes;
						break;
					}
					case 'token':
						resposta.conteudo += (dados as EventoToken).texto;
						break;
					case 'substituir':
						resposta.conteudo = (dados as EventoSubstituir).texto;
						break;
					case 'fontes':
						resposta.fontes = (dados as EventoFontes).fontes;
						break;
					case 'fim': {
						const d = dados as EventoFim;
						resposta.id = d.mensagem_id;
						resposta.status = 'pronta';
						terminou = true;
						anunciado = d.sem_fonte
							? 'Resposta pronta, sem fonte no material.'
							: 'Resposta pronta.';
						break;
					}
					case 'erro': {
						const d = dados as EventoErro;
						tirar(resposta);
						if (pergunta.id < 0) pergunta.id = d.mensagem_id;
						pergunta.pode_tentar_novamente = d.pode_tentar_novamente;
						avisar(d.message);
						terminou = true;
						break;
					}
				}
			});

			if (!terminou) {
				tirar(resposta);
				pergunta.pode_tentar_novamente = pergunta.id > 0;
				avisar(MENSAGEM_STREAM_INTERROMPIDO);
			}
		} catch (e) {
			tirar(resposta);
			if (pergunta.id > 0) {
				// A pergunta já está salva no backend: fica na conversa, com "tentar de novo"
				pergunta.pode_tentar_novamente = true;
				avisar(sinal.aborted ? MENSAGEM_CANCELADA : mensagemDoErro(e, MENSAGEM_REDE));
			} else {
				// Recusada (ou cancelada) antes de ser salva: sai da conversa
				tirar(pergunta);
				avisar(sinal.aborted ? MENSAGEM_ENVIO_CANCELADO : mensagemDoErro(e, MENSAGEM_REDE));
			}
		} finally {
			gerando = false;
			controlador = null;
			if (conversaDoPedido) {
				// Trocou de conversa no meio: a lista guardada daquela ficou velha e sai do cache
				if (conversaAtualId === conversaDoPedido) guardarMensagens(conversaDoPedido);
				else invalidarCache(chavesCache.mensagens(disciplinaId, conversaDoPedido));
			}
		}
	}

	/** `volta_em` vem no topo do JSON do erro de limite (RF-35). */
	function lerVoltaEm(corpo: string): string | null {
		try {
			const json = JSON.parse(corpo) as { volta_em?: unknown };
			return typeof json.volta_em === 'string' ? json.volta_em : null;
		} catch {
			return null;
		}
	}

	/**
	 * UC-18: envia a pergunta. Devolve `false` quando ela não chegou a ser aceita (recusa,
	 * limite, falha de rede antes de salvar): a tela devolve o texto para a caixa.
	 */
	async function enviar(texto: string): Promise<boolean> {
		const conteudo = texto.trim();
		if (!conteudo || gerando || limite) return false;
		erro = null;

		let conversaId = conversaAtualId;
		if (!conversaId) {
			try {
				const conversa = await chatApi.criarConversa(disciplinaId, teste, materialId);
				definirConversas([conversa, ...conversas]);
				conversaId = conversa.id;
				conversaAtualId = conversa.id;
				pedidoMensagens++;
			} catch (e) {
				erro = mensagemDoErro(e, MENSAGEM_REDE);
				return false;
			}
		}

		mensagens.push({
			id: -1,
			chave: novaChave(),
			autor: 'aluno',
			conteudo,
			fontes: [],
			avaliacao: null,
			criado_em: agoraIso(),
			pode_tentar_novamente: false,
			status: 'pronta'
		});
		const pergunta = mensagens[mensagens.length - 1];

		await transmitir(chatApi.urlMensagens(disciplinaId, conversaId, teste), { conteudo }, pergunta);
		const enviada = pergunta.id > 0;
		const conversa = conversas.find((c) => c.id === conversaId);
		if (enviada && conversa && !conversa.titulo) {
			// O título vem da primeira pergunta (o backend corta no tamanho dele): só aí a lista recarrega
			void atualizarListaEmSilencio();
		} else if (enviada && conversa) {
			// Nas outras, basta subir a conversa para o topo, sem chamar a API
			const atualizada = { ...conversa, atualizado_em: agoraIso() };
			definirConversas([atualizada, ...conversas.filter((c) => c.id !== conversaId)]);
		}
		return enviada;
	}

	/** UC-18: gera de novo a resposta de uma pergunta que ficou sem resposta (não conta no limite). */
	async function tentarNovamente(mensagemId: number): Promise<void> {
		if (gerando || !conversaAtualId) return;
		const pergunta = mensagens.find((m) => m.id === mensagemId && m.autor === 'aluno');
		if (!pergunta) return;
		await transmitir(
			chatApi.urlTentarNovamente(disciplinaId, conversaAtualId, mensagemId, teste),
			undefined,
			pergunta
		);
	}

	/** Interrompe a resposta em andamento. */
	function cancelar(): void {
		controlador?.abort();
	}

	/** UC-20, RF-33: útil (1) ou não útil (-1). Só para aluno; pode trocar o voto. */
	async function avaliar(mensagemId: number, valor: 1 | -1): Promise<void> {
		if (teste || !conversaAtualId) return;
		const mensagem = mensagens.find((m) => m.id === mensagemId);
		if (!mensagem) return;
		const anterior = mensagem.avaliacao;
		mensagem.avaliacao = valor; // otimista
		const conversaId = conversaAtualId;
		try {
			await chatApi.avaliar(disciplinaId, conversaId, mensagemId, { valor });
		} catch (e) {
			mensagem.avaliacao = anterior;
			erro = mensagemDoErro(e, MENSAGEM_REDE);
		}
		if (conversaAtualId === conversaId && !gerando) guardarMensagens(conversaId);
	}

	async function atualizarListaEmSilencio(): Promise<void> {
		try {
			definirConversas(await chatApi.listarConversas(disciplinaId, teste, materialId));
		} catch {
			// A lista antiga continua valendo
		}
	}

	function limparErro(): void {
		erro = null;
	}

	return {
		get teste() {
			return teste;
		},
		get conversas() {
			return conversas;
		},
		get conversaAtualId() {
			return conversaAtualId;
		},
		get mensagens() {
			return mensagens;
		},
		get carregandoConversas() {
			return carregandoConversas;
		},
		get carregandoMensagens() {
			return carregandoMensagens;
		},
		get gerando() {
			return gerando;
		},
		get erro() {
			return erro;
		},
		get limite() {
			return limite;
		},
		get restantes() {
			return restantes;
		},
		/** Texto curto para leitores de tela quando uma resposta termina. */
		get anunciado() {
			return anunciado;
		},
		iniciar,
		carregarConversas,
		abrirConversa,
		novaConversa,
		enviar,
		tentarNovamente,
		cancelar,
		avaliar,
		limparErro
	};
}

export type Chat = ReturnType<typeof useChat>;

/** Por que não dá para perguntar agora: o bloqueio da página ou o limite diário de mensagens. */
export function motivoBloqueio(chat: Chat, bloqueio: string | null): string | null {
	return bloqueio ?? (chat.limite ? 'Limite diário atingido.' : null);
}
