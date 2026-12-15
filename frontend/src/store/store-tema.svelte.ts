// Tema claro (padrão) ou escuro, guardado no navegador.
// O app.html aplica a classe .dark antes da pintura; este store mantém a escolha em sincronia.
// Regras em docs/design/DESIGN.md (seção 9).

export type Tema = 'claro' | 'escuro';

const CHAVE = 'aivo-tema';

class StoreTema {
	atual = $state<Tema>('claro');

	iniciar() {
		this.atual = localStorage.getItem(CHAVE) === 'escuro' ? 'escuro' : 'claro';
		this.aplicar();
	}

	definir(tema: Tema) {
		this.atual = tema;
		localStorage.setItem(CHAVE, tema);
		this.aplicar();
	}

	alternar() {
		this.definir(this.atual === 'escuro' ? 'claro' : 'escuro');
	}

	private aplicar() {
		const raiz = document.documentElement;
		raiz.classList.toggle('dark', this.atual === 'escuro');
		// A barra do navegador no celular acompanha o tema escolhido (cor do token `canvas`)
		const canvas = getComputedStyle(raiz).getPropertyValue('--canvas').trim();
		if (canvas) {
			for (const meta of document.querySelectorAll<HTMLMetaElement>('meta[name="theme-color"]')) {
				meta.content = canvas;
			}
		}
	}
}

export const storeTema = new StoreTema();
