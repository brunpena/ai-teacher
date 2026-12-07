import { defineEnvVars } from '@sveltejs/kit/env';

const opcional = (valor: string | undefined) => valor || undefined;

export const variables = defineEnvVars({
	API_URL: {
		description: 'URL do FastAPI (ou do Nginx local). Só o servidor do SvelteKit usa.',
		schema: (valor) => (valor || 'http://localhost:8000').replace(/\/+$/, '')
	},
	INTERNAL_KEY: {
		description:
			'Header secreto X-Internal-Key enviado ao FastAPI. Igual ao INTERNAL_KEY do backend.',
		schema: opcional
	},
	DOMINIO_BASE: {
		description: 'Domínio das escolas: utfpr.<DOMINIO_BASE>. Em produção, aivo.app.',
		schema: (valor) => valor || 'localhost'
	},
	ESCOLA_PADRAO: {
		description: 'Slug usado quando o endereço não tem subdomínio (ex.: localhost:5173 no dev).',
		schema: opcional
	}
});
