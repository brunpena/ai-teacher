import 'katex/dist/katex.min.css';
import DOMPurify from 'dompurify';
import hljs from 'highlight.js/lib/core';
import bash from 'highlight.js/lib/languages/bash';
import c from 'highlight.js/lib/languages/c';
import cpp from 'highlight.js/lib/languages/cpp';
import csharp from 'highlight.js/lib/languages/csharp';
import css from 'highlight.js/lib/languages/css';
import java from 'highlight.js/lib/languages/java';
import javascript from 'highlight.js/lib/languages/javascript';
import json from 'highlight.js/lib/languages/json';
import python from 'highlight.js/lib/languages/python';
import sql from 'highlight.js/lib/languages/sql';
import typescript from 'highlight.js/lib/languages/typescript';
import xml from 'highlight.js/lib/languages/xml';
import katexModulo from '@vscode/markdown-it-katex';
import MarkdownIt, { type RendererRule } from 'markdown-it';

/**
 * Markdown das respostas do tutor (RF-32): código com destaque de sintaxe e fórmulas com KaTeX.
 * Pesado (~160 KB gzip com o CSS e as fontes do KaTeX): só é baixado sob demanda, pelo
 * `conteudo-markdown.svelte`. Não importe este módulo de forma estática em componentes.
 *
 * Segurança (XSS): o texto vem do modelo, então é tratado como não confiável.
 * - `html: false`: HTML cru no texto vira texto escapado, nunca tag.
 * - markdown-it já recusa links `javascript:`/`vbscript:`/`data:` (validateLink).
 * - No navegador, o HTML final ainda passa pelo DOMPurify. No servidor (SSR) não há DOM,
 *   e a saída do markdown-it com `html: false` já não tem HTML vindo do texto.
 */

// O plugin é CommonJS: no Node (SSR) o import padrão chega embrulhado em `{ default }`
const katex = (katexModulo as unknown as { default?: typeof katexModulo }).default ?? katexModulo;

const LINGUAGENS = {
	bash,
	c,
	cpp,
	csharp,
	css,
	java,
	javascript,
	json,
	python,
	sql,
	typescript,
	xml
};
for (const [nome, definicao] of Object.entries(LINGUAGENS)) hljs.registerLanguage(nome, definicao);
hljs.registerAliases(['sh', 'shell'], { languageName: 'bash' });
hljs.registerAliases(['js'], { languageName: 'javascript' });
hljs.registerAliases(['ts'], { languageName: 'typescript' });
hljs.registerAliases(['py'], { languageName: 'python' });
hljs.registerAliases(['html', 'svg'], { languageName: 'xml' });
hljs.registerAliases(['c++'], { languageName: 'cpp' });
hljs.registerAliases(['cs', 'c#'], { languageName: 'csharp' });

const md = new MarkdownIt({
	html: false,
	linkify: true,
	breaks: true,
	highlight(codigo: string, linguagem: string): string {
		const nome = linguagem && hljs.getLanguage(linguagem) ? linguagem : null;
		const corpo = nome
			? hljs.highlight(codigo, { language: nome, ignoreIllegals: true }).value
			: md.utils.escapeHtml(codigo);
		const rotulo = nome ? `<span class="md-codigo-rotulo">${md.utils.escapeHtml(nome)}</span>` : '';
		return `<pre class="md-codigo">${rotulo}<code class="hljs">${corpo}</code></pre>`;
	}
}).use(katex, { throwOnError: false, enableFencedBlocks: true });

// Sem imagens: o navegador carrega `![](https://site/?dados=...)` sozinho, sem clique. Um
// material com instrução escondida poderia fazer o tutor mandar a conversa para fora assim.
// A sintaxe fica como texto.
md.disable('image');

// Links do modelo abrem em outra aba, sem passar o opener nem o referrer
const linkPadrao: RendererRule =
	md.renderer.rules.link_open ??
	((tokens, i, opcoes, _env, self) => self.renderToken(tokens, i, opcoes));
md.renderer.rules.link_open = (tokens, i, opcoes, env, self) => {
	tokens[i].attrSet('target', '_blank');
	tokens[i].attrSet('rel', 'noopener noreferrer nofollow');
	return linkPadrao(tokens, i, opcoes, env, self);
};

/**
 * Os modelos costumam escrever fórmulas com `\( \)` e `\[ \]`; o plugin do KaTeX lê `$ $` e
 * `$$ $$`. Converte fora dos blocos de código, para não mexer em código do aluno.
 */
function normalizarFormulas(texto: string): string {
	return texto
		.split(/(```[\s\S]*?(?:```|$)|`[^`\n]*`)/g)
		.map((parte, i) =>
			i % 2 === 1
				? parte
				: parte
						.replace(/\\\[([\s\S]+?)\\\]/g, (_, f: string) => `\n$$${f}$$\n`)
						.replace(/\\\(([\s\S]+?)\\\)/g, (_, f: string) => `$${f.trim()}$`)
		)
		.join('');
}

let purificadorConfigurado = false;

function sanitizar(html: string): string {
	if (typeof window === 'undefined' || !DOMPurify.isSupported) return html;
	if (!purificadorConfigurado) {
		// O DOMPurify tira o `target`; o hook devolve junto com o `rel` seguro
		DOMPurify.addHook('afterSanitizeAttributes', (no) => {
			if (no.tagName === 'A' && no.getAttribute('href')) {
				no.setAttribute('target', '_blank');
				no.setAttribute('rel', 'noopener noreferrer nofollow');
			}
		});
		purificadorConfigurado = true;
	}
	return DOMPurify.sanitize(html);
}

/** Markdown → HTML seguro para `{@html}`. */
export function renderizarMarkdown(texto: string): string {
	if (!texto) return '';
	return sanitizar(md.render(normalizarFormulas(texto)));
}
