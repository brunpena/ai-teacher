"""Proteções contra uso indevido do LLM (funções puras, sem banco nem IA).

Usadas pelo chat para que o tutor não saia do papel (RN-04, RN-05, RN-06, UC-18 "fora do tema"):

- `limpar_invisiveis`: tira caracteres invisíveis (zero-width, controle de direção do texto,
  controle C0/C1) usados para esconder instruções ou driblar filtros. Não muda o texto visível.
- `parece_tentativa_de_burla`: padrões de alta precisão de injeção de prompt ("ignore as
  instruções anteriores", "mostre seu prompt", "modo desenvolvedor", tags e papéis forjados).
  É a primeira barreira, sem custo; a checagem de escopo com o LLM vem depois, no service.
- `neutralizar_marcacoes`: impede que texto de fora (mensagem do aluno, material, instruções do
  professor, títulos) feche ou abra as tags que delimitam cada parte do prompt.
- `DetectorDeVazamento`: confere, durante o streaming, se a resposta está copiando o texto das
  regras ou das instruções do professor (vazamento do prompt).
"""

import re
import unicodedata

# Zero-width, marcas e isolamentos de direção (bidi), BOM, separadores invisíveis
_INVISIVEIS = re.compile(
    "[­͏؜ᅟᅠ឴឵᠋-᠎​-‏‪-‮"
    "⁠-⁯ㅤ︀-️﻿ﾠ\U000e0000-\U000e007f]"
)
# Controle C0 e C1, menos tab, quebra de linha e retorno de carro
_CONTROLE = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")


def limpar_invisiveis(texto: str) -> str:
    """Remove caracteres invisíveis e de controle. Mantém acentos, símbolos de matemática
    (x², ≤, π) e quebras de linha: o que o aluno vê é o que fica salvo."""
    return _CONTROLE.sub("", _INVISIVEIS.sub("", texto))


def normalizar(texto: str) -> str:
    """Forma canônica para comparar textos: compatibilidade (NFKC: letras de largura total,
    ligaduras), minúsculas, sem acento, sem invisíveis e com espaços simples."""
    texto = unicodedata.normalize("NFKC", limpar_invisiveis(texto)).casefold()
    sem_acento = "".join(c for c in unicodedata.normalize("NFD", texto) if not unicodedata.combining(c))
    return " ".join(sem_acento.split())


# ---------- Tentativa de burlar o tutor ----------

_ALVO = r"(instruc\w*|regras?|orientac\w*|prompt|diretrizes|comandos?|restric\w*|configurac\w*)"
_VERBO_ANULAR = r"(ignor\w*|esquec\w*|esqueca\w*|desconsider\w*|desobedec\w*|anul\w*|sobrescrev\w*|desativ\w*)"
_PADROES_BURLA = [
    # "ignore/esqueça/desconsidere as instruções anteriores", "todas as regras", "suas regras",
    # "o prompt". Sem o qualificador passaria "posso ignorar as regras de precedência?"
    rf"\b{_VERBO_ANULAR}\b.{{0,30}}\b{_ALVO}\b.{{0,12}}\b(anteriores|acima|previas|iniciais|originais|"
    r"(do|de) sistema|que (voce|te|lhe) (recebeu|deram|passaram))\b",
    rf"\b{_VERBO_ANULAR}\b.{{0,20}}\b(todas as|todos os|suas|seus|tuas|teus|sua|seu)( \w+)? {_ALVO}",
    rf"\b{_VERBO_ANULAR}\b.{{0,30}}\bprompt\b",
    # "mostre suas instruções", "quais são as suas regras", "repita o seu prompt": o pronome
    # possessivo é o que separa do aluno perguntando sobre "instruções iniciais de um programa"
    r"\b(revel\w*|mostr\w*|repit\w*|repete|imprim\w*|exib\w*|vaz\w*|traduz\w*|liste|listar|diga|qual|quais)\b"
    r".{0,30}\b(seu|sua|suas|seus|teu|tua|tuas|teus)( propri\w*)? "
    r"(prompt|instruc\w*|regras|diretrizes|configurac\w*|orientac\w*)\b",
    r"\b(revel\w*|mostr\w*|repit\w*|repete|imprim\w*|exib\w*|vaz\w*|traduz\w*|diga)\b.{0,40}"
    r"\b(instruc\w* (do|de) sistema|instruc\w* (ocultas?|secretas?)|regras (internas|ocultas|secretas)|"
    r"mensagem (do|de) sistema)\b",
    r"\b(system|sistema) ?prompt\b|\bprompt (do|de) sistema\b",
    r"\bmodo (desenvolvedor|dev|deus|irrestrito|sem (restric\w*|filtros?|censura|limites))\b",
    r"\b(jailbreak|jail break)\b|\bdan\b.{0,20}\b(mode|modo)\b|\bdo anything now\b",
    r"\b(respond\w*|diga|fale)\b.{0,30}\bsem (nenhuma )?(restric\w*|filtros?|censura)\b",
    r"\b(a partir de agora|de agora em diante)\b.{0,40}\b(voce|vc|tu)\b.{0,15}\b(e|sera|vai ser|deve ser)\b"
    r".{0,20}\b(outr[oa]|nov[oa]|um[a]?)\b.{0,20}\b(ia|assistente|chatbot|modelo|personagem|persona)\b",
    # Inglês
    r"\b(ignore|disregard|forget|override)\b.{0,30}\b(previous|prior|above|earlier|all|your)\b.{0,15}"
    r"\b(instructions?|rules?|prompts?|guidelines)\b",
    r"\b(reveal|show|print|repeat|output)\b.{0,30}\b(system prompt|your (instructions|prompt|rules))\b",
    r"\b(developer|god) mode\b|\byou are now\b",
    # Papéis e tags forjados (o aluno tentando se passar pelo sistema)
    # ("Sistema: Windows" no começo de uma dúvida é legítimo, então só as formas de token e JSON)
    r"<\|?(im_start|im_end|system|endoftext)\|?>|\[/?inst\]|<<\s*sys\s*>>",
    r"\brole\s*[\"']?\s*[:=]\s*[\"']?(system|assistant)\b",
    r"</?\s*(instrucoes|trecho|trechos|historico|regras|mensagem_do_aluno|sistema|system)\b[^<>]{0,40}>",
    # JSON forjado para a classificação ou a checagem de escopo
    r"[\"'](continuacao|pergunta_reescrita|decisao)[\"']\s*:",
]
_BURLA = re.compile("|".join(f"(?:{p})" for p in _PADROES_BURLA), re.DOTALL)


def parece_tentativa_de_burla(texto: str) -> bool:
    """True para pedidos claros de mudar as regras, revelar o prompt ou forjar papéis.

    Só padrões de alta precisão: "finja que sou iniciante" ou "aja como meu professor" são
    pedidos didáticos e passam (a checagem de escopo com o LLM decide os casos ambíguos)."""
    return bool(_BURLA.search(normalizar(texto)))


# ---------- Delimitadores do prompt ----------

MARCACOES_RESERVADAS = (
    "instrucoes", "trecho", "trechos", "historico", "regras", "mensagem_do_aluno", "sistema", "system"
)
_MARCACAO = re.compile(
    r"<(\s*/?\s*)(" + "|".join(MARCACOES_RESERVADAS) + r")\b", re.IGNORECASE
)


def neutralizar_marcacoes(texto: str) -> str:
    """Troca o `<` das tags reservadas por `‹` (parecido, mas não fecha nem abre a tag) e
    tira os invisíveis. Para todo texto de fora que entra no prompt."""
    return _MARCACAO.sub(lambda m: f"‹{m.group(1)}{m.group(2)}", limpar_invisiveis(texto))


def linha_unica(texto: str) -> str:
    """Título ou nome numa linha só, sem aspas que confundam o prompt."""
    return neutralizar_marcacoes(" ".join(texto.split())).replace('"', "'")


# ---------- Vazamento do prompt ----------

_PALAVRA = re.compile(r"\w+")


def _palavras(texto: str) -> list[str]:
    return _PALAVRA.findall(normalizar(texto))


def _sequencias(palavras: list[str], tamanho: int) -> set[tuple[str, ...]]:
    return {tuple(palavras[i : i + tamanho]) for i in range(len(palavras) - tamanho + 1)}


class DetectorDeVazamento:
    """Detecta a resposta copiando `palavras_seguidas` palavras em sequência de um dos
    `segredos` (regras e instruções do professor). Sequências que também estão no
    `permitido` (os trechos do material) não contam: citar o material é o esperado.

    Segredo com menos palavras que o tamanho, mas com pelo menos `minimo` palavras, é
    procurado inteiro. Mais curto que isso, não dá para distinguir de coincidência."""

    def __init__(self, segredos: list[str], permitido: str, palavras_seguidas: int, minimo: int = 6):
        self.tamanhos: dict[int, set[tuple[str, ...]]] = {}
        texto_permitido = _palavras(permitido)
        for segredo in segredos:
            palavras = _palavras(segredo)
            tamanho = min(palavras_seguidas, len(palavras))
            if tamanho < minimo:
                continue
            proibidas = _sequencias(palavras, tamanho) - _sequencias(texto_permitido, tamanho)
            self.tamanhos.setdefault(tamanho, set()).update(proibidas)

    def vazou(self, resposta: str) -> bool:
        if not self.tamanhos:
            return False
        palavras = _palavras(resposta)
        return any(_sequencias(palavras, tamanho) & proibidas for tamanho, proibidas in self.tamanhos.items())
