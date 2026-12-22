"""Copia trechos de notícias oficiais, sem reescrever. Só parágrafos inteiros."""
from __future__ import annotations

import re
import unicodedata
from html.parser import HTMLParser
from urllib.parse import urlsplit

# host -> ids/classes que envolvem o corpo da notícia
CONTAINERS = {
    "www.gov.br": {"documentDescription", "parent-fieldname-text", "content-core"},
    "www.fazenda.mg.gov.br": {"conteudo"},
}
MAX_TOTAL = 1600
MAX_PARAGRAFOS = 7
CONDICOES = (
    r"se nao\b", r"\bsob pena\b", r"\bprazo", r"\bate (o dia |as |o )?\d", r"\ba partir d",
    r"\bentre \d", r"\b(precisa|precisam|precisara|deve|devem|devera|deverao)\b", r"\bmulta",
    r"\bcancelad", r"\b(nao )?(sera|serao) (devolvid|cobrad|exigid)", r"\bvoltam a ser", r"\bobrigat",
    r"\bsuspens", r"\bvencid",
)


def _norm(texto: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if not unicodedata.combining(c))


def pode_ler(url: str) -> bool:
    partes = urlsplit(url or "")
    return partes.scheme == "https" and partes.hostname in CONTAINERS and "/noticias/" in partes.path


class _Corpo(HTMLParser):
    VAZIAS = {"br", "img", "hr", "input", "meta", "link", "source", "area", "wbr", "embed", "col"}

    def __init__(self, marcas: set[str]):
        super().__init__(convert_charrefs=True)
        self.marcas, self.pilha, self.atual, self.paragrafos = marcas, [], None, []

    def handle_starttag(self, tag, attrs):
        if tag == "br" and self.atual is not None:
            self.atual.append(" ")
        if tag in self.VAZIAS:
            return
        a = dict(attrs)
        nomes = {a.get("id") or ""} | set((a.get("class") or "").split())
        dentro = bool(self.marcas & nomes) or any(d for _, d in self.pilha)
        self.pilha.append((tag, dentro))
        if dentro and (tag in {"p", "li"} or "documentDescription" in nomes):
            self._fecha()
            self.atual = []

    def handle_endtag(self, tag):
        if tag in {"p", "li", "div", "ul", "ol"}:
            self._fecha()
        for i in range(len(self.pilha) - 1, -1, -1):
            if self.pilha[i][0] == tag:
                del self.pilha[i:]
                break

    def handle_data(self, data):
        if self.atual is not None and not any(t in {"script", "style"} for t, _ in self.pilha):
            self.atual.append(data)

    def _fecha(self):
        if self.atual is not None:
            texto = re.sub(r"\s+", " ", "".join(self.atual)).strip()
            if texto and texto not in self.paragrafos:
                self.paragrafos.append(texto)
        self.atual = None


def extrair(html: str, url: str) -> dict | None:
    """Retorna {"trechos": [...], "trechosParciais": bool} ou None."""
    leitor = _Corpo(CONTAINERS[urlsplit(url).hostname])
    leitor.feed(html)
    leitor._fecha()
    uteis = [
        p for p in leitor.paragrafos
        if len(p) >= 60 and not p.startswith(("Por ", "Foto", "“", '"'))
    ]
    if not uteis:
        return None

    def pontos(i: int) -> int:
        texto = _norm(uteis[i])
        total = sum(1 for padrao in CONDICOES if re.search(padrao, texto))
        return total + (100 if i < 2 else 0)  # abertura da notícia sempre primeiro

    escolhidos, tamanho = [], 0
    for i in sorted(range(len(uteis)), key=lambda i: (-pontos(i), i)):
        if pontos(i) == 0 or len(escolhidos) >= MAX_PARAGRAFOS:
            continue
        if tamanho + len(uteis[i]) > MAX_TOTAL:
            continue
        escolhidos.append(i)
        tamanho += len(uteis[i])
    if not escolhidos:
        return None
    return {
        "trechos": [uteis[i] for i in sorted(escolhidos)],
        "trechosParciais": len(escolhidos) < len(uteis),
    }
