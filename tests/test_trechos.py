from collector import trechos

GOV = "https://www.gov.br/pgfn/pt-br/assuntos/noticias/2026/x"
MG = "https://www.fazenda.mg.gov.br/noticias/2026/x/index.html"
ABRE = "A partir do dia 1º de janeiro de 2027, o cancelamento das dívidas do MEI será automático e gratuito."
SEGUNDO = "Segundo a estimativa da Procuradoria, ao todo serão quatro milhões de contribuintes beneficiados."
DAS = "Quem continuar ativo precisa pagar o DAS de janeiro a junho de 2027. Se não pagar, o perdão será cancelado."
SOLTO = "O estoque de dívidas na Procuradoria soma doze bilhões de reais, segundo o balanço do órgão."


def test_copia_paragrafos_inteiros_e_mantem_condicao():
    html = (f'<nav><p>Menu que não faz parte da notícia, com prazo até 10 de maio.</p></nav>'
            f'<div id="parent-fieldname-text"><p>Por Fulana</p><p>{ABRE}</p><p>{SEGUNDO}</p>'
            f'<p>{SOLTO}</p><ul><li><p>{DAS}</p></li></ul></div>')
    r = trechos.extrair(html, GOV)
    assert r == {"trechos": [ABRE, SEGUNDO, DAS], "trechosParciais": True}


def test_pagina_da_fazenda_mg():
    html = f'<div id="conteudo"><p></p><p>{ABRE}<br>{DAS}</p></div>'
    assert trechos.extrair(html, MG)["trechos"] == [f"{ABRE} {DAS}"]


def test_sem_corpo_reconhecido_nao_inventa():
    assert trechos.extrair(f"<p>{ABRE}</p>", GOV) is None


def test_so_le_noticia_oficial():
    assert trechos.pode_ler(GOV) and trechos.pode_ler(MG)
    assert not trechos.pode_ler("https://news.google.com/rss/articles/x")
    assert not trechos.pode_ler("http://www.gov.br/x/noticias/y")
