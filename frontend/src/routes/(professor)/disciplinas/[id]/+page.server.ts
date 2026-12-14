import { redirect } from '@sveltejs/kit';
import type { PageServerLoad } from './$types';

// A disciplina abre no painel.
export const load: PageServerLoad = ({ params }) => {
	redirect(307, `/disciplinas/${params.id}/painel`);
};
