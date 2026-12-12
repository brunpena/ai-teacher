import { redirect } from '@sveltejs/kit';
import { sair } from '#lib/server/auth.ts';
import type { RequestHandler } from './$types';

// UC-05: revoga a sessão na API, apaga os cookies e volta ao login.
// Só POST: o SvelteKit confere a origem de formulários, então outro site não consegue deslogar ninguém.
export const POST: RequestHandler = async (event) => {
	await sair(event);
	redirect(303, '/login');
};
