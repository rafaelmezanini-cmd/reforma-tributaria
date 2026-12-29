#!/usr/bin/env python3
"""
Baixa e converte para Markdown toda a legislação listada em scripts/catalogo.json.

Uso (a partir da raiz do repositório):
    python3 -I scripts/atualizar.py              # baixa/atualiza tudo
    python3 -I scripts/atualizar.py --so lc-214-2025 decreto-12955-2026
    python3 -I scripts/atualizar.py --descobrir  # lista atos novos (CGIBS, Receita, Senado, Câmara) fora do catálogo
    bash scripts/rotina_diaria.sh                # rotina diária completa (descoberta + atualização + pacotes + commit)

Fontes:
  camara    -> Câmara dos Deputados (LegIn): usa o "Texto Atualizado" (consolidado) quando existir
  camara_cf -> Constituição/ADCT atualizados da Câmara (descobre sozinho a versão da EC mais recente)
  url_html  -> HTML direto (ex.: Constituição atualizada da Câmara)
  cgibs_pdf -> PDF do portal cgibs.gov.br (convertido com pdftotext)
  receita   -> Sistema de Normas da Receita Federal (texto vigente/compilado via API pública)
  senado    -> Senado Federal (publicação original + anexos + retificações), para normas que a Câmara
               ainda não indexou; trocar por "camara" quando o texto consolidado estiver disponível
  govbr     -> nota/comunicado oficial publicado em www.gov.br (Fazenda, Receita, PGFN, AGU): extrai o
               corpo da página (#parent-fieldname-text) com título, subtítulo e datas de publicação/atualização

Requisitos: python3, pandoc, pdftotext (poppler-utils), python3-bs4 e markdownify (opcional).
"""
import argparse
import datetime
import html as htmlmod
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOGO = os.path.join(ROOT, "scripts", "catalogo.json")
DIR_LEG = os.path.join(ROOT, "legislacao")
DIR_ORIG = os.path.join(ROOT, "originais")
UA = "Mozilla/5.0 (X11; Linux x86_64) reforma-tributaria-repo/1.0"
HOJE = datetime.date.today().isoformat()
FORCAR = False  # --forcar: regrava os arquivos mesmo sem mudança de conteúdo (após mudar a conversão)

RECEITA_API = "https://normasinternet2.receita.fazenda.gov.br/api/consulta-externa/ato/{id}/visao/{visao}"
RECEITA_VIEW = "https://normasinternet2.receita.fazenda.gov.br/#/consulta/externa/{id}"
RECEITA_BUSCA = "https://normas.receita.fazenda.gov.br/api/indexacao/ato/pesquisar"


# ----------------------------------------------------------------------------- utilidades
def baixar(url, data=None, headers=None, tentativas=4, timeout=180):
    h = {"User-Agent": UA}
    if headers:
        h.update(headers)
    ult = None
    for i in range(tentativas):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            ult = e
            if e.code in (403, 404, 410):  # bloqueio ou inexistente: repetir não adianta
                break
            time.sleep(2 * (i + 1))
        except Exception as e:  # noqa: BLE001
            ult = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"falha ao baixar {url}: {ult}")


def salvar(caminho, conteudo):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    modo = "wb" if isinstance(conteudo, bytes) else "w"
    with open(caminho, modo, **({} if modo == "wb" else {"encoding": "utf-8"})) as f:
        f.write(conteudo)


def salvar_se_mudou(caminho, conteudo, ignorar=r"^(baixado_em: .*|Gerado automaticamente .*)$"):
    """Grava só se o conteúdo mudou (desconsiderando linhas de data). Evita commits diários sem mudança real.
    Retorna True se o arquivo foi criado ou alterado."""
    if os.path.exists(caminho) and not FORCAR:
        antigo = open(caminho, encoding="utf-8").read()
        def limpa(t):  # ignora datas e diferenças só de espaços
            t = re.sub(ignorar, "", t, flags=re.M)
            return "\n".join(re.sub(r"[ \t\u00a0]+", " ", ln).strip() for ln in t.splitlines())
        if limpa(antigo) == limpa(conteudo):
            return False
    salvar(caminho, conteudo)
    return True


def texto_html(fragmento):
    t = re.sub(r"<br\s*/?>", "\n", fragmento or "", flags=re.I)
    # Fechamento de link/estilo colado à pontuação ("...2020</a>, e") não deve virar "2020 , e".
    t = re.sub(r"</(?:a|span|b|strong|i|em|u|font)>(?=[,.;:)])", "", t, flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = htmlmod.unescape(t)
    return re.sub(r"[ \t\u00a0]+", " ", t).strip()


RE_TITULO = re.compile(r"^(LIVRO|T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O|Se[çc][ãa]o|SUBSE[ÇC][ÃA]O|Subse[çc][ãa]o|ANEXO|Anexo)\s+([IVXLCDM]+|[ÚU]NICO|[ÚU]nica|[0-9]+)\b")
NIVEL = {"LIVRO": "##", "TÍTULO": "###", "TITULO": "###", "CAPÍTULO": "####", "CAPITULO": "####",
         "SEÇÃO": "#####", "SECAO": "#####", "SUBSEÇÃO": "######", "SUBSECAO": "######", "ANEXO": "##"}


def marcar_titulos(linhas):
    """Transforma LIVRO/TÍTULO/CAPÍTULO/Seção/Anexo em cabeçalhos Markdown (facilita navegação e busca)."""
    out, bloco = [], False
    for ln in linhas:
        if ln.startswith("```"):  # não mexe no interior de blocos de código (tabelas com leiaute preservado)
            bloco = not bloco
            out.append(ln)
            continue
        s = ln.strip().strip("*").strip()
        m = RE_TITULO.match(s)
        if m and not bloco and len(s) < 220 and not s.endswith(";") and "......" not in s:
            chave = m.group(1).upper().replace("Ç", "C").replace("Ã", "A").replace("Í", "I")
            chave = {"TITULO": "TITULO", "CAPITULO": "CAPITULO", "SECAO": "SECAO", "SUBSECAO": "SUBSECAO"}.get(chave, chave)
            nivel = {"LIVRO": "##", "TITULO": "###", "CAPITULO": "####", "SECAO": "#####",
                     "SUBSECAO": "######", "ANEXO": "##"}.get(chave, "####")
            out.append(f"{nivel} {s}")
        else:
            out.append(ln)
    return out


def limpar_md(md):
    linhas = []
    for ln in md.splitlines():
        if ln.strip() in ("", "\\", "\u00a0") or re.fullmatch(r"[\s\u00a0\\]*", ln):
            linhas.append("")
            continue
        # recuo feito com espaços não separáveis (comum nas páginas da Câmara) atrapalha buscas como "^Art\. 1º"
        ln = re.sub(r"^[ \u00a0]*\u00a0[ \u00a0]*(?=\S)", "", ln)
        # "Art.3ºA fruição" / "§ 3ºA nova" (espaços perdidos na fonte) -> "Art. 3º A fruição", para a busca "^Art\. 3º"
        ln = re.sub(r"^Art\.(?=\d)", "Art. ", ln)
        ln = re.sub(r"^((?:Art\.|§) \d+º)(?=[A-ZÁÉÍÓÚÂÊÔÃÕÇ](?:[a-zà-ü]| ))", r"\1 ", ln)  # não toca "§ 1ºA." (= § 1º-A)
        linhas.append(ln.rstrip())
    md = "\n".join(marcar_titulos(linhas))
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"


def cabecalho(item, extra):
    meta = {
        "id": item["id"],
        "titulo": item["titulo"],
        "categoria": item["categoria"],
        "fonte": item["fonte"],
    }
    meta.update({k: v for k, v in extra.items() if v})
    if item.get("situacao"):
        meta["situacao"] = item["situacao"]
    if item.get("nota"):
        meta["nota"] = item["nota"]
    meta["baixado_em"] = HOJE
    linhas = ["---"]
    for k, v in meta.items():
        if isinstance(v, list):
            linhas.append(f"{k}:")
            linhas += [f"  - {json.dumps(x, ensure_ascii=False)}" for x in v]
        else:
            linhas.append(f"{k}: {json.dumps(v, ensure_ascii=False)}")
    linhas.append("---")
    return "\n".join(linhas) + "\n\n"


# ----------------------------------------------------------------------------- Câmara (LegIn)
def camara_dados(url_norma):
    pag = baixar(url_norma).decode("utf-8", "ignore")
    links = re.findall(r'href="([^"]+)"', pag)
    abs_ = [urllib.parse.urljoin(url_norma, l) for l in links]
    atual = [l for l in abs_ if "normaatualizada" in l and l.endswith(".html")]
    orig = [l for l in abs_ if "publicacaooriginal" in l and l.endswith(".html")]
    anexos = sorted({l for l in abs_ if re.search(r"-anexo-p[el]\.pdf$", l)})
    corpo = re.sub(r"<script.*?</script>|<style.*?</style>", "", pag, flags=re.S)
    txt = htmlmod.unescape(re.sub(r"<[^>]+>", "\n", corpo))
    txt = re.sub(r"[ \t\u00a0]+", " ", txt)
    txt = re.sub(r"\n\s*\n+", "\n", txt)
    ementa = re.search(r"EMENTA:\s*\n(.+?)\n", txt)
    situacao = re.search(r"Situação:\s*\n(.+?)\n", txt)
    vide = []
    m = re.search(r"Vide Norma\(s\):\s*\n(.*?)\n(?:Indexação|Assuntos|Observação|$)", txt, flags=re.S)
    if m:
        bloco = re.sub(r"\s*\n\s*", " ", m.group(1)).strip()
        partes = re.split(r"\s+(?=(?:Decreto|Lei|Medida|Emenda|Resolução|Portaria|Constituição|Ato|Instrução|Mensagem)\b[^()]{3,140}\((?:Poder|Congresso|Senado|Câmara|Mesa|Presid)[^)]*\)\s*-\s*\()", bloco)
        vide = [re.sub(r"\s+\.", ".", v.strip()) for v in partes if v.strip()]
    return {
        "texto_url": (atual or orig or [None])[0],
        "texto_tipo": "texto atualizado/consolidado (Câmara)" if atual else "publicação original",
        "anexos": anexos,
        "ementa": ementa.group(1).strip() if ementa else None,
        "situacao_camara": situacao.group(1).strip() if situacao else None,
        "vide": vide,
    }


CF_PAGINA = "https://www2.camara.leg.br/atividade-legislativa/legislacao/constituicao1988"


def camara_cf_url(parte):
    """Acha, na página da Constituição da Câmara, o texto atualizado mais recente (maior número de EC).
    parte = "cf" (texto permanente) ou "adct". Prefere HTML; usa PDF só se for de EC mais nova."""
    pag = baixar(CF_PAGINA).decode("utf-8", "ignore")
    cands = []
    for href in set(re.findall(r'href="([^"]+\.(?:html|pdf))"', pag)):
        u = urllib.parse.urljoin(CF_PAGINA, href)
        nome = urllib.parse.unquote(u.rsplit("/", 1)[-1]).lower()
        m = re.search(r"ec[\s_-]*(\d{2,3})", nome)
        if not m:
            continue
        eh_adct = "adct" in nome
        if (parte == "adct") != eh_adct:
            continue
        if parte == "cf" and "textoatualizado" not in nome.replace(" ", ""):
            continue
        cands.append((int(m.group(1)), u.endswith(".html"), u))
    if not cands:
        raise RuntimeError("texto da Constituição não encontrado na página da Câmara")
    # o link HTML às vezes aparece antes de o arquivo existir: testa do mais novo para o mais antigo
    for ec, _, u in sorted(cands, reverse=True):
        try:
            raw = baixar(u, tentativas=2)
        except Exception:  # noqa: BLE001
            continue
        if len(raw) > 100000:
            return ec, u, raw
    raise RuntimeError("nenhum arquivo da Constituição pôde ser baixado")


def simplificar_tabelas(s):
    """Expande células mescladas (rowspan/colspan) e reduz cada célula a texto simples,
    para que o pandoc gere tabelas Markdown em vez de '[TABLE]'."""
    try:
        from bs4 import BeautifulSoup
    except Exception:  # noqa: BLE001
        return s
    sopa = BeautifulSoup(s, "html.parser")
    for tab in reversed(sopa.find_all("table")):
        grade, pend, nota = [], {}, []
        for tr in tab.find_all("tr"):
            if tr.find_parent("table") is not tab:
                continue
            linha, col = [], 0
            celulas = [c for c in tr.find_all(["td", "th"]) if c.find_parent("tr") is tr]
            # linha de uma célula só, mesclada em várias colunas: guarda o colspan para,
            # se for a última linha da tabela (nota de rodapé), tirá-la da tabela
            nota.append(int(celulas[0].get("colspan", 1) or 1) if len(celulas) == 1
                        and str(celulas[0].get("colspan", "1")).isdigit() else 0)
            for c in celulas:
                while (col in pend) and pend[col][0] > 0:
                    linha.append(pend[col][1]); pend[col][0] -= 1; col += 1
                txt = " ".join(c.get_text(" ", strip=True).split()).replace("|", "/")
                try:
                    cs = max(1, int(c.get("colspan", 1)))
                    rs = max(1, int(c.get("rowspan", 1)))
                except ValueError:
                    cs, rs = 1, 1
                for k in range(cs):
                    linha.append(txt if k == 0 else "")
                    if rs > 1:
                        pend[col] = [rs - 1, txt]
                    col += 1
            while (col in pend) and pend[col][0] > 0:
                linha.append(pend[col][1]); pend[col][0] -= 1; col += 1
            if any(x for x in linha):
                grade.append(linha)
            else:
                nota.pop()
        if not grade:
            tab.decompose()
            continue
        n = max(len(l) for l in grade)
        rodape = []
        while len(grade) > 2 and n > 1 and nota and nota[-1] >= n:
            rodape.insert(0, grade.pop()[0])
            nota.pop()
        nova = sopa.new_tag("table")
        for i, l in enumerate(grade):
            tr = sopa.new_tag("tr")
            for x in l + [""] * (n - len(l)):
                td = sopa.new_tag("th" if i == 0 else "td")
                td.string = x
                tr.append(td)
            nova.append(tr)
        tab.replace_with(nova)
        for txt in reversed(rodape):
            p = sopa.new_tag("p")
            p.string = txt
            nova.insert_after(p)
    return str(sopa)


def recortar_conteudo_camara(s):
    """Páginas de "publicação original" da Câmara vêm dentro do layout do portal (menus, rodapé etc.).
    Mantém só o texto da norma: do preâmbulo/título até o bloco "Publicação" (DOU)."""
    i = s.find('id="content"')
    if i < 0 or 'class="textoNorma"' not in s:
        return s
    inicios = [s.find(x, i) for x in ('<p class="preambulo"', "<h1")]
    inicios = [x for x in inicios if x >= 0]
    if not inicios:
        return s
    ini = min(inicios)
    k = s.find('class="publicacoesTI"', ini)
    if k >= 0:
        fim = s.find("</div>", s.find("</ul>", k)) + len("</div>")
    else:
        fim = s.find("<!-- con", ini)
        fim = fim if fim > 0 else len(s)
    return '<html><head><meta charset="utf-8"></head><body>' + s[ini:fim] + "</body></html>"


def html_para_md(html_bytes):
    s = html_bytes.decode("utf-8", "ignore") if isinstance(html_bytes, bytes) else html_bytes
    m = re.search(r'name="changed" content="([^"]+)"', s)
    atualizado = m.group(1)[:10] if m else None
    s = recortar_conteudo_camara(s)
    s = re.sub(r"<img[^>]*>", "", s, flags=re.I)
    s = simplificar_tabelas(s)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(s)
        tmp = tf.name
    try:
        md = subprocess.run(["pandoc", "-f", "html", "-t", "gfm-raw_html", "--wrap=none", tmp],
                            check=True, capture_output=True, text=True).stdout
    finally:
        os.unlink(tmp)
    # remove links internos da Câmara mantendo o texto das anotações "(Redação dada pela ...)"
    md = re.sub(r"\[(\*?\([^\]]*?\)\*?)\]\(https?://[^)]*camara\.leg\.br[^)]*\)", r"\1", md)
    md = re.sub(r"\[([^\]]+)\]\(https?://www2\.camara\.leg\.br/legin[^)]*\)", r"\1", md)
    # links do Senado/LexML para outras normas (textos obtidos no Senado): mantém só o texto
    md = re.sub(r"\[([^\]]+)\]\(https?://(?:normas\.leg\.br|www\.lexml\.gov\.br)[^)]*\)", r"\1", md)
    md = re.sub(r"^\*\*CÂMARA DOS DEPUTADOS\*\*\s*$|^Centro de Documentação e Informação\s*$", "", md, flags=re.M)
    return limpar_md(md), atualizado


def pdf_para_md(caminho_pdf):
    txt = subprocess.run(["pdftotext", "-q", "-enc", "UTF-8", caminho_pdf, "-"], capture_output=True, text=True).stdout
    return limpar_md(refluir(txt))


RE_ESTRUT = re.compile(
    r"^(Art\.|Artigo|§|Parágrafo|PARÁGRAFO|[IVXLCDM]+\s*[-–—]|[a-z]\)|[0-9]+\.\s|[0-9]+\s*[-–—]|LIVRO|T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O|Se[çc][ãa]o|"
    r"SUBSE[ÇC][ÃA]O|Subse[çc][ãa]o|ANEXO|Anexo|RESOLVE|RESOLVEM|DECRETA|“|\"|O PRESIDENTE|A PRESIDENTE|O SECRET|O COMIT|O CONSELHO|Bras[íi]lia|Fica|•|-\s)")


def refluir(txt):
    """Junta linhas quebradas do PDF preservando a estrutura de artigos/parágrafos/incisos."""
    brutas = txt.replace("\f", "\n").splitlines()
    linhas = []
    for ln in brutas:
        s = ln.strip()
        if re.fullmatch(r"\d{1,4}", s):          # número de página
            continue
        if re.search(r"\.{5,}\s*\d+\s*$", s):    # linhas de sumário com pontilhado
            continue
        linhas.append(s)
    out = []
    for s in linhas:
        if not s:
            if out and out[-1] != "":
                out.append("")
            continue
        if out and out[-1] != "":
            ant = out[-1]
            maius = lambda x: len(x) > 3 and sum(c.isupper() for c in x if c.isalpha()) >= 0.85 * max(1, sum(c.isalpha() for c in x))
            fim_frase = re.search(r"[.;:!?]([”\"')]*)$", ant)
            if not RE_ESTRUT.match(s) and not fim_frase and not maius(ant) and not maius(s):
                out[-1] = (ant[:-1] if ant.endswith("-") and not ant.endswith(" -") else ant + " ") + s
                continue
        out.append(s)
    # parágrafo em branco entre dispositivos
    res = []
    for s in out:
        if s and res and res[-1] != "" and RE_ESTRUT.match(s):
            res.append("")
        res.append(s)
    return "\n".join(res)


# ----------------------------------------------------------------------------- Receita Federal
def pdf_anexo_md(cam):
    """Anexo em PDF da Receita. Se for basicamente uma tabela (muitas linhas curtas, uma célula por linha
    no texto corrido), guarda o leiaute do pdftotext num bloco de texto, preservando as colunas;
    senão, converte como texto normativo (pdf_para_md)."""
    corrido = subprocess.run(["pdftotext", cam, "-"], capture_output=True, text=True).stdout
    linhas = [l.strip() for l in corrido.splitlines() if l.strip()]
    curtas = sum(1 for l in linhas if len(l) < 25)
    if len(linhas) >= 20 and curtas / len(linhas) > 0.6:
        lay = subprocess.run(["pdftotext", "-layout", cam, "-"], capture_output=True, text=True).stdout
        lay = "\n".join(l.rstrip() for l in lay.replace("\f", "\n").splitlines())
        lay = re.sub(r"\n{3,}", "\n\n", lay).strip("\n")
        return "```text\n" + lay + "\n```"
    return pdf_para_md(cam)


def anexo_binario(info, id_ato, id_seg):
    """Converte anexos embutidos (base64) da API da Receita: HTML -> Markdown, PDF -> texto."""
    import base64
    aviso = "[Anexo em arquivo binário — consultar o texto oficial no link da fonte]"
    if not isinstance(info, dict):
        return aviso
    b64 = info.get("arquivoBinario")
    nome = info.get("nomeArquivoBinario") or ""
    raw = b""
    if b64:
        try:
            raw = base64.b64decode(b64)
        except Exception:  # noqa: BLE001
            raw = b""
    if not raw and info.get("idArquivoBinario"):
        url = f"https://normasinternet2.receita.fazenda.gov.br/api/consulta-externa/ato/{id_ato}/anexo/{info['idArquivoBinario']}"
        try:
            raw = baixar(url)
        except Exception:  # noqa: BLE001
            return aviso + f" ({nome})"
    if not raw:
        return aviso
    base = os.path.join(DIR_ORIG, "receita", f"{id_ato}-anexo-{info.get('idArquivoBinario') or id_seg}")
    rotulo = f"**[{nome}]**\n\n" if nome else ""
    if raw[:4] == b"%PDF":
        salvar(base + ".pdf", raw)
        return rotulo + pdf_anexo_md(base + ".pdf")
    if raw[:2] == b"PK" and nome.lower().endswith((".docx", ".odt")):
        ext = os.path.splitext(nome)[1].lower()
        salvar(base + ext, raw)
        md = subprocess.run(["pandoc", base + ext, "-t", "gfm-raw_html", "--wrap=none"], capture_output=True, text=True).stdout
        return rotulo + limpar_md(md)
    if raw[:2] == b"PK" or nome.lower().endswith((".xlsx", ".xls", ".ods", ".csv")):
        ext = os.path.splitext(nome)[1].lower() or ".bin"
        salvar(base + ext, raw)
        return rotulo + f"[Planilha anexa salva em {os.path.relpath(base + ext, ROOT)}]"
    cab = raw[:2000].lower()
    if b"<html" in cab or b"<table" in cab or b"<p" in cab:
        salvar(base + ".html", raw)
        try:
            html_txt = raw.decode("utf-8")
        except UnicodeDecodeError:
            html_txt = raw.decode("cp1252", "ignore")
        md, _ = html_para_md(html_txt)
        return md
    return aviso + f" (tipo {info.get('idTipoArquivo')})"


RECEITA_FALHAS_SEGUIDAS = 0  # se o visualizador da Receita estiver bloqueando, para de insistir


def receita_fora(item):
    """True se o ato não pôde ser obtido no visualizador da Receita (guarda o resultado para reuso)."""
    try:
        RECEITA_CACHE[item["idAto"]] = receita_md(item["idAto"])
        return False
    except Exception:  # noqa: BLE001
        return True


RECEITA_CACHE = {}


def receita_md(id_ato):
    global RECEITA_FALHAS_SEGUIDAS
    if RECEITA_FALHAS_SEGUIDAS >= 3:
        raise RuntimeError("visualizador da Receita indisponível nesta execução (3 falhas seguidas); texto anterior preservado")
    dados, erro = None, None
    for visao in ("vigente", "multivigente", "original"):
        try:
            dados = json.loads(baixar(RECEITA_API.format(id=id_ato, visao=visao), tentativas=2))
            if dados.get("outrosSegmentos") or dados.get("ementas"):
                break
        except Exception as e:  # noqa: BLE001
            erro = e
            if "HTTP Error 403" in str(e):  # bloqueio do servidor: as outras visões também falham
                break
            continue
    if not dados:
        RECEITA_FALHAS_SEGUIDAS += 1
        raise RuntimeError(f"ato {id_ato} indisponível na Receita ({erro})")
    RECEITA_FALHAS_SEGUIDAS = 0
    try:
        from markdownify import markdownify as mdf
    except Exception:  # noqa: BLE001
        mdf = None
    partes = [f"# {dados.get('epigrafeCompleta', '')}".strip(), ""]
    if dados.get("dadosPublicacao"):
        partes += [f"*{dados['dadosPublicacao']}*", ""]
    for e in dados.get("ementas") or []:
        partes += [f"> {texto_html(e.get('textoIntegra'))}", ""]
    hist = [texto_html(h.get("texto")) for h in dados.get("historico") or [] if h.get("texto")]
    if hist:
        partes += ["**Histórico:** " + " ".join(hist), ""]
    segs = sorted(dados.get("outrosSegmentos") or [], key=lambda s: s.get("ordemSegmentoAto") or 0)
    for s in segs:
        if s.get("omitir"):
            continue
        bruto = s.get("textoIntegra") or ""
        if "<table" in bruto.lower() and mdf:
            t = mdf(bruto, heading_style="ATX").strip()
        else:
            t = texto_html(bruto)
        if s.get("arquivoBinario"):
            # Anexo rotulado só com o número do artigo (p.ex. a tabela do "Art. 1º"): o rótulo não vira
            # uma segunda linha "Art. 1º", que confundiria a busca por artigo.
            if re.fullmatch(r"Art\. \d+[ºo°]?\.?", t):
                t = f"*(Tabela do {t.replace('Art.', 'art.')})*"
            t += "\n\n" + anexo_binario(s["arquivoBinario"], id_ato, s.get("idSegmento"))
        if not t:
            continue
        if s.get("tachado"):
            t = f"~~{t}~~"
        partes += [t, ""]
    md = limpar_md("\n".join(partes))
    meta = {
        "epigrafe": dados.get("epigrafeCompleta"),
        "publicacao": dados.get("dadosPublicacao"),
        "vigente": dados.get("vigente"),
        "visao": dados.get("visao"),
    }
    return md, meta, dados


# ----------------------------------------------------------------------------- processamento
# ----------------------------------------------------------------------------- Senado Federal (normas)
SENADO_DETALHE = "https://legis.senado.leg.br/dadosabertos/legislacao/{id}"
SENADO_PUB = "https://legis.senado.leg.br/norma/{id}/publicacao/{bin}"


def senado_corpo(html_bytes):
    """A página de publicação do Senado traz o texto da norma como documento HTML aninhado dentro do
    layout do portal (div#conteudoPrincipal). Devolve só esse documento."""
    from bs4 import BeautifulSoup
    sopa = BeautifulSoup(html_bytes.decode("utf-8", "ignore") if isinstance(html_bytes, bytes) else html_bytes,
                         "html.parser")
    cont = sopa.find(id="conteudoPrincipal")
    corpos = cont.find_all("body") if cont else []
    if not corpos:
        raise RuntimeError("texto da norma não encontrado na página do Senado")
    return '<html><head><meta charset="utf-8"></head><body>' + corpos[-1].decode_contents() + "</body></html>"


def senado_md(item):
    """Texto de publicação original do Senado (lei + anexos + retificações), para normas que a Câmara
    ainda não indexou. Item: {"fonte": "senado", "id_senado": <código da norma no Senado>}."""
    ids = item["id_senado"]
    d = json.loads(baixar(SENADO_DETALHE.format(id=ids), headers={"Accept": "application/json"}))
    doc = d["DetalheDocumento"]["documentos"]["documento"]
    doc = doc[0] if isinstance(doc, list) else doc
    pubs = (doc.get("publicacoes") or {}).get("publicacao") or []
    pubs = [pubs] if isinstance(pubs, dict) else pubs
    ordem = {"PUB": 0, "ANX": 1, "RET": 2}
    pubs = sorted([p for p in pubs if p.get("idBinario") and p.get("tipo") in ordem],
                  key=lambda p: (ordem[p["tipo"]], int(p.get("numeroIdentificacao") or 0), p.get("id")))
    if not any(p["tipo"] == "PUB" for p in pubs):
        raise RuntimeError("publicação original não encontrada no Senado")
    partes, publicacao, retificacoes = [], None, []
    for p in pubs:
        raw = baixar(SENADO_PUB.format(id=ids, bin=p["idBinario"]))
        salvar(os.path.join(DIR_ORIG, "senado", f"{item['id']}-{p['tipo'].lower()}-{p['idBinario']}.html"), raw)
        md, _ = html_para_md(senado_corpo(raw))
        if p["tipo"] == "PUB":
            publicacao = f"{p.get('fonte', '').strip()}, p. {p.get('pagina')}".replace("  ", " ")
        elif p["tipo"] == "RET":
            retificacoes.append(p.get("fonte", "").strip())
            md = re.sub(r"^\s*RETIFICA[ÇC][ÃA]O\s*\n", "", md, count=1)
            md = f"## RETIFICAÇÃO ({' '.join(p.get('fonte', 'DOU').split())})\n\n" + md
        partes.append(md.strip())
    ident = doc.get("identificacao") or {}
    extra = {"ementa": doc.get("ementa"), "url_fonte": f"https://legis.senado.leg.br/norma/{ids}",
             "url_lexml": ident.get("urlDocumento"), "id_senado": ids,
             "tipo_texto": "publicação original (Senado Federal), sem consolidação",
             "publicacao": " ".join((publicacao or "").split()), "retificacoes": retificacoes}
    return "\n\n".join(partes) + "\n", extra


# ----------------------------------------------------------------------------- gov.br (notas oficiais)
def govbr_md(url):
    """Extrai de uma página de notícia/nota do portal gov.br (Plone) o título, o subtítulo, as datas e o corpo."""
    from bs4 import BeautifulSoup
    try:
        from markdownify import markdownify as mdf
    except Exception:  # noqa: BLE001
        mdf = None
    raw = baixar(url)
    sopa = BeautifulSoup(raw.decode("utf-8", "replace"), "html.parser")
    corpo = sopa.find(id="parent-fieldname-text")
    if corpo is None:
        raise RuntimeError("corpo da nota (#parent-fieldname-text) não encontrado na página do gov.br")
    def txt(sel):
        el = sopa.select_one(sel)
        return " ".join(el.get_text(" ").split()) if el else None
    titulo = txt("h1.documentFirstHeading")
    subtitulo = txt(".documentDescription")
    publicado = txt(".documentPublished")
    atualizado = txt(".documentModified")
    for lixo in corpo.select("script, style, iframe, blockquote.instagram-media"):
        lixo.decompose()
    if mdf:
        texto = mdf(str(corpo), heading_style="ATX", bullets="-").strip()
    else:
        texto = "\n\n".join(" ".join(p.get_text(" ").split()) for p in corpo.find_all(["p", "li", "h2", "h3"]))
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    partes = [f"# {titulo}" if titulo else "", f"> {subtitulo}" if subtitulo else ""]
    datas = " · ".join(x for x in (publicado, atualizado) if x)
    if datas:
        partes.append(f"*{datas}*")
    partes.append(texto)
    def data(rotulo):
        m = re.search(r"(\d{2}/\d{2}/\d{4})", rotulo or "")
        return m.group(1) if m else None
    extra = {"url_fonte": url, "subtitulo": subtitulo, "publicado_em": data(publicado),
             "atualizado_no_portal_em": data(atualizado),
             "tipo_texto": "nota/comunicado oficial (gov.br) — não é norma; orienta a aplicação da decisão do STF"}
    return "\n\n".join(x for x in partes if x) + "\n", raw, extra


def processar(item):
    cat_dir = os.path.join(DIR_LEG, item["categoria"])
    destino = os.path.join(cat_dir, item["id"] + ".md")
    extra = {}
    fonte = item["fonte"]
    if fonte == "camara":
        d = camara_dados(item["url"])
        if not d["texto_url"]:
            raise RuntimeError("texto não encontrado na página da Câmara")
        raw = baixar(d["texto_url"])
        salvar(os.path.join(DIR_ORIG, "camara", item["id"] + ".html"), raw)
        md, atualizado = html_para_md(raw)
        # O PDF de anexos da Câmara é guardado em originais/; só é anexado ao .md quando o HTML
        # não trouxer os anexos (evita duplicar o texto).
        for i, a in enumerate(d["anexos"], 1):
            try:
                pdf = baixar(a)
                cam = os.path.join(DIR_ORIG, "camara", f"{item['id']}-anexo-{i}.pdf")
                salvar(cam, pdf)
                if "[TABLE]" in md or not re.search(r"^#+ ANEXO", md, flags=re.M):
                    md += f"\n\n## ANEXOS (extraídos do PDF publicado separadamente — {a})\n\n" + pdf_para_md(cam)
            except Exception as e:  # noqa: BLE001
                md += f"\n\n[Anexo não baixado: {a} — {e}]\n"
        extra = {"ementa": d["ementa"], "url_fonte": item["url"], "url_texto": d["texto_url"],
                 "tipo_texto": d["texto_tipo"], "texto_atualizado_pela_camara_em": atualizado,
                 "situacao_camara": d["situacao_camara"], "normas_relacionadas_camara": d["vide"]}
    elif fonte == "camara_cf":
        ec, url, raw = camara_cf_url(item.get("parte", "cf"))
        ext = ".pdf" if url.endswith(".pdf") else ".html"
        cam = os.path.join(DIR_ORIG, "camara", item["id"] + ext)
        for velho in (".pdf", ".html"):
            if velho != ext and os.path.exists(os.path.join(DIR_ORIG, "camara", item["id"] + velho)):
                os.unlink(os.path.join(DIR_ORIG, "camara", item["id"] + velho))
        salvar(cam, raw)
        if ext == ".pdf":
            md, atualizado = pdf_para_md(cam), None
        else:
            md, atualizado = html_para_md(raw)
        item = dict(item, titulo=f"{item['titulo']} (até a EC {ec})")
        extra = {"url_fonte": url, "atualizado_ate_ec": ec, "texto_atualizado_pela_camara_em": atualizado,
                 "formato_original": ext[1:]}
    elif fonte == "url_html":
        raw = baixar(item["url"])
        salvar(os.path.join(DIR_ORIG, "camara", item["id"] + ".html"), raw)
        md, atualizado = html_para_md(raw)
        extra = {"url_fonte": item["url"], "texto_atualizado_pela_camara_em": atualizado}
    elif fonte == "cgibs_pdf":
        nome = os.path.basename(urllib.parse.urlparse(item["url"]).path)
        cam = os.path.join(DIR_ORIG, "cgibs", nome)
        salvar(cam, baixar(item["url"]))
        md = pdf_para_md(cam)
        if len(md) < 400:
            md += "\n\n[ATENÇÃO: PDF digitalizado ou sem texto extraível — consultar o original.]\n"
        extra = {"url_fonte": item["url"], "arquivo_original": os.path.relpath(cam, ROOT)}
    elif fonte == "receita" and not os.path.exists(destino) and item.get("pdf_cgibs") and receita_fora(item):
        # Norma nova, mas o visualizador da Receita está fora do ar: usa provisoriamente o PDF do DOU
        # publicado pelo CGIBS. Na próxima execução com a Receita no ar, o texto é substituído.
        nome = os.path.basename(urllib.parse.urlparse(item["pdf_cgibs"]).path)
        cam = os.path.join(DIR_ORIG, "cgibs", nome)
        salvar(cam, baixar(item["pdf_cgibs"]))
        md = pdf_para_md(cam)
        extra = {"url_fonte": RECEITA_VIEW.format(id=item["idAto"]), "id_ato_receita": item["idAto"],
                 "pdf_cgibs": item["pdf_cgibs"],
                 "tipo_texto": "provisório: extraído do PDF do DOU publicado pelo CGIBS (a Receita estava indisponível)"}
    elif fonte == "receita":
        md, meta, dados = RECEITA_CACHE.pop(item["idAto"], None) or receita_md(item["idAto"])
        salvar(os.path.join(DIR_ORIG, "receita", f"{item['id']}.json"), json.dumps(dados, ensure_ascii=False))
        for id_ret in item.get("retificacoes") or []:
            try:
                md_r, meta_r, dados_r = receita_md(id_ret)
                salvar(os.path.join(DIR_ORIG, "receita", f"{item['id']}-retificacao-{id_ret}.json"),
                       json.dumps(dados_r, ensure_ascii=False))
                corpo_r = re.sub(r"^# .*\n", "", md_r, count=1)
                md += f"\n\n## RETIFICAÇÃO ({meta_r.get('publicacao') or 'DOU'})\n\n" + corpo_r
            except Exception as e:  # noqa: BLE001
                md += f"\n\n[Retificação {id_ret} não baixada: {e}]\n"
        extra = {"url_fonte": RECEITA_VIEW.format(id=item["idAto"]), "id_ato_receita": item["idAto"], **meta}
        if item.get("pdf_cgibs"):
            nome = os.path.basename(urllib.parse.urlparse(item["pdf_cgibs"]).path)
            cam = os.path.join(DIR_ORIG, "cgibs", nome)
            if not os.path.exists(cam):
                try:
                    salvar(cam, baixar(item["pdf_cgibs"]))
                except Exception:  # noqa: BLE001
                    pass
            extra["pdf_cgibs"] = item["pdf_cgibs"]
    elif fonte == "senado":
        md, extra = senado_md(item)
    elif fonte == "govbr":
        md, raw, extra = govbr_md(item["url"])
        salvar(os.path.join(DIR_ORIG, "govbr", item["id"] + ".html"), raw)
    else:
        raise RuntimeError(f"fonte desconhecida: {fonte}")
    mudou = salvar_se_mudou(destino, cabecalho(item, extra) + md)
    extra.setdefault("titulo_gerado", item["titulo"])
    return destino, extra, mudou


def gerar_indice(catalogo, resultados):
    linhas = [
        "# Índice da legislação da Reforma Tributária",
        "",
        f"Gerado automaticamente por `scripts/atualizar.py` em {HOJE}. Total: {len(catalogo)} normas.",
        "",
        "Legenda de fontes: **Câmara** = texto consolidado da Câmara dos Deputados (LegIn); **CGIBS** = PDF oficial do Comitê Gestor do IBS; **Receita** = Sistema de Normas da RFB (texto vigente/compilado); **gov.br** = nota/comunicado oficial publicado no portal gov.br (não normativo).",
        "",
    ]
    nomes = {
        "01-constituicao": "Constituição e Emenda Constitucional",
        "02-leis-complementares": "Leis Complementares",
        "02-leis-ordinarias": "Leis ordinárias (Imposto Seletivo 2027 — Lei 15.588/2026)",
        "03-medidas-provisorias": "Medidas Provisórias",
        "04-decretos": "Decretos (Regulamento da CBS)",
        "05-cgibs-resolucoes": "Resoluções do Comitê Gestor do IBS (inclui o Regulamento do IBS)",
        "06-cgibs-portarias": "Portarias do Comitê Gestor do IBS",
        "07-atos-conjuntos-rfb-cgibs": "Atos Conjuntos RFB/CGIBS",
        "08-atos-tecnicos-conjuntos": "Atos Técnicos Conjuntos RFB/CGIBS",
        "09-ministerio-da-fazenda": "Ministério da Fazenda (Portarias e Portarias Conjuntas MF/CGIBS)",
        "10-receita-federal": "Receita Federal (Portarias, INs, ADI)",
        "11-simples-nacional": "Simples Nacional (CGSN) — opção pelo regime regular do IBS/CBS",
        "12-guias-orientativos": "Guias orientativos (não normativos)",
        "13-senado-federal": "Senado Federal (Resoluções — alíquotas de referência)",
        "14-stf-e-comunicados-oficiais": "STF (acordo que adia o início da cobrança para 1º/3/2027) e comunicados oficiais",
        "90-correlatas": "Legislação correlata",
    }
    rotulo = {"camara": "Câmara", "url_html": "Câmara", "camara_cf": "Câmara", "cgibs_pdf": "CGIBS", "receita": "Receita", "senado": "Senado", "govbr": "gov.br"}
    atual = None
    for it in catalogo:
        if it["categoria"] != atual:
            atual = it["categoria"]
            linhas += ["", f"## {nomes.get(atual, atual)}", "", "| Norma | Arquivo | Fonte | Situação |", "|---|---|---|---|"]
        r = resultados.get(it["id"], {})
        sit = it.get("situacao") or r.get("situacao_camara") or ("vigente" if r.get("vigente") else "") or ""
        if r.get("vigente") is False:
            sit = "não vigente/revogada"
        url = r.get("url_fonte") or it.get("url") or ""
        arq = f"legislacao/{it['categoria']}/{it['id']}.md"
        titulo = r.get("titulo_gerado") or it["titulo"]
        linhas.append(f"| {titulo} | [{it['id']}.md]({arq}) | [{rotulo.get(it['fonte'], it['fonte'])}]({url}) | {sit} |")
    salvar_se_mudou(os.path.join(ROOT, "INDICE.md"), "\n".join(linhas) + "\n")


SUMARIO_IDS = ["lc-214-2025", "lc-227-2026", "lei-15588-2026", "mp-1399-2026", "decreto-12955-2026",
               "resolucao-cgibs-06-2026-regulamento-ibs", "ec-132-2023"]


def gerar_sumario(catalogo):
    """Sumário estrutural (Livro/Título/Capítulo/Seção -> artigo inicial e linha) das normas principais."""
    por_id = {it["id"]: it for it in catalogo}
    out = ["# Sumário estrutural das normas principais", "",
           f"Gerado automaticamente por `scripts/atualizar.py` em {HOJE}.",
           "Cada item mostra o primeiro artigo da divisão e a **linha** no arquivo (use-a como `offset` ao ler o arquivo).", ""]
    for nid in SUMARIO_IDS:
        it = por_id.get(nid)
        if not it:
            continue
        rel = f"legislacao/{it['categoria']}/{nid}.md"
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            continue
        linhas = open(p, encoding="utf-8").read().splitlines()
        out += ["", f"## {it['titulo']}", "", f"Arquivo: [`{rel}`]({rel})", ""]
        n = len(linhas)
        for i, ln in enumerate(linhas):
            m = re.match(r"^(#{2,6}) (.+)$", ln)
            if not m:
                continue
            nivel, titulo = len(m.group(1)), m.group(2).strip()
            if re.fullmatch(r"(LIVRO|T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O|Se[çc][ãa]o|SUBSE[ÇC][ÃA]O|Subse[çc][ãa]o|ANEXO|Anexo)\s+\S+", titulo):
                for j in range(i + 1, min(n, i + 4)):
                    s = linhas[j].strip().strip("*").strip()
                    if s and not s.startswith("#") and not s.startswith("Art") and len(s) < 220:
                        titulo += " — " + s
                        break
                    if s:
                        break
            art = ""
            for j in range(i + 1, n):
                if re.match(r"^#{2,6} ", linhas[j]):
                    break
                ma = re.match(r"^\**(Art\. ?\d+[\-A-Z]*[ºo°]?)", linhas[j])
                if ma:
                    art = ma.group(1)
                    break
            ind = "  " * (nivel - 2)
            out.append(f"{ind}- {titulo}" + (f" — {art}" if art else "") + f" (linha {i + 1})")
    salvar_se_mudou(os.path.join(ROOT, "SUMARIO.md"), "\n".join(out) + "\n")


# ----------------------------------------------------------------------------- descoberta de atos novos
IGNORADOS = os.path.join(ROOT, "scripts", "ignorados.json")
NOVIDADES = os.path.join(ROOT, "scripts", "novidades.json")
SENADO_LISTA = "https://legis.senado.leg.br/dadosabertos/legislacao/lista?tipo={tipo}&ano={ano}"
# prefixo do id no catálogo para cada tipo de norma do Senado (dados abertos)
SENADO_PREFIXO = {"EMC": "ec", "LCP": "lc", "LEI": "lei", "MPV": "mp", "DEC": "decreto", "RSF": "resolucao-senado"}
SENADO_CAMARA = {"EMC": "Emenda Constitucional", "LCP": "Lei Complementar", "LEI": "Lei", "MPV": "Medida Provisória",
                 "DEC": "Decreto", "RSF": "Resolução do Senado Federal"}
RE_REFORMA = re.compile(
    r"(\bIBS\b|\bCBS\b|Bens e Servi[çc]os|Imposto Seletivo|Comit[êe] Gestor do Imposto|reforma tribut[áa]ria|"
    r"Lei Complementar n[ºo°]? ?(214|227|235)\b|Emenda Constitucional n[ºo°]? ?132\b|Decreto n[ºo°]? ?12\.?955|"
    r"al[íi]quota de refer[êe]ncia|split payment|devolu[çc][ãa]o personalizada|cashback|Fundo de Compensa[çc][ãa]o de Benef[íi]cios|"
    r"legisla[çc][ãa]o tribut[áa]ria)",
    re.I)


def _ignorados():
    if os.path.exists(IGNORADOS):
        d = json.load(open(IGNORADOS, encoding="utf-8"))
        return {str(x) for x in d.get("chaves", [])}
    return set()


def descobrir(catalogo, saida_json=None):
    """Procura atos novos nas fontes oficiais que ainda não estão no catálogo.

    Itens já analisados e considerados fora do escopo ficam em scripts/ignorados.json (campo "chaves":
    URL do PDF do CGIBS, "receita:<idAto>" ou "senado:<TIPO>-<numero>-<ano>") e não são listados de novo.
    O resultado também é gravado em scripts/novidades.json (usado pela rotina diária)."""
    urls_cat = {it.get("url") for it in catalogo} | {it.get("pdf_cgibs") for it in catalogo}
    ids_cat = {it.get("idAto") for it in catalogo}
    for it in catalogo:
        ids_cat |= set(it.get("retificacoes") or [])
    ids_txt = {it["id"] for it in catalogo}
    ign = _ignorados()
    novidades = []

    def add(fonte, chave, descricao, link, extra=None):
        if chave in ign or any(n["chave"] == chave for n in novidades):
            return
        n = {"fonte": fonte, "chave": chave, "descricao": descricao, "link": link}
        n.update(extra or {})
        novidades.append(n)

    print("== CGIBS: PDFs publicados que não estão no catálogo")
    for pag in ("resolucoes", "regulamentos", "atos-conjuntos", "atos-tecnicos-conjuntos", "portarias", "guia-orientativo-pdf"):
        try:
            s = baixar(f"https://cgibs.gov.br/{pag}").decode("utf-8", "ignore")
        except Exception as e:  # noqa: BLE001
            print("  erro", pag, e)
            add("erro", f"erro:cgibs:{pag}", f"falha ao consultar cgibs.gov.br/{pag}: {e}", "")
            continue
        for href, txt in re.findall(r'<a[^>]+href="(/upload/arquivos/[^"]+\.pdf)"[^>]*>(.*?)</a>', s, flags=re.S):
            u = "https://cgibs.gov.br" + href
            if u not in urls_cat:
                add("cgibs", u, f"[{pag}] {texto_html(txt)[:160]}", u, {"pagina": pag})

    print("== Receita Federal: atos com termos da reforma que não estão no catálogo")
    termos = ['"Contribuição Social sobre Bens e Serviços"', '"Imposto sobre Bens e Serviços"', '"Lei Complementar nº 214"',
              '"Lei Complementar nº 227"', 'CGIBS', '"Imposto Seletivo"', '"Decreto nº 12.955"', '"regime regular do IBS"',
              '"split payment"']
    def data_iso(d):
        """A API passou a devolver datas como dd/mm/aaaa (antes, ISO). Normaliza para aaaa-mm-dd."""
        d = (d or "")[:10]
        m = re.match(r"(\d{2})/(\d{2})/(\d{4})$", d)
        return f"{m.group(3)}-{m.group(2)}-{m.group(1)}" if m else d

    for termo in termos:
        r, ult = None, None
        # Mudanças da API em dez/2026: o campo "skipAggregations" passou a ser obrigatório (sem ele: HTTP 400
        # "Failed to read request") e a ordenação por data de publicação passou de "dataPublicacao" para
        # "publicacao" (a antiga é ignorada). Tenta a forma atual e, se a API recusar, a antiga.
        for col in ("publicacao", "dataPublicacao"):
            corpo = {"tipoData": "dataPublicacao", "tiposAtosSelecionados": "", "orgaosSelecionados": "", "numeroAto": "",
                     "dataInicio": "", "dataFim": "", "publicado": True, "internet": True, "apenasAtosVigentes": False,
                     "apenasAtosInternos": False, "termo": termo, "refino": {}, "ordenacaoColuna": col,
                     "ordenacaoDirecao": "desc", "paginacaoPaginaAtual": 1, "paginacaoQuantidadePorPagina": 100,
                     "skipAggregations": False}
            try:
                r = json.loads(baixar(RECEITA_BUSCA, data=json.dumps(corpo).encode(), tentativas=2,
                                      headers={"Content-Type": "application/json; charset=UTF-8"}))
                break
            except Exception as e:  # noqa: BLE001
                ult = e
        if r is None:
            print("  erro", termo, ult)
            add("erro", f"erro:receita:{termo}", f"falha na busca da Receita ({termo}): {ult}", "")
            continue
        for a in r.get("atos", []):
            if a["idAto"] in ids_cat:
                continue
            t = a.get("tipoAto")
            t = t.get("siglaTipoAto") if isinstance(t, dict) else t
            if t in ("SC", "SCI"):  # soluções de consulta ficam fora do repositório
                continue
            add("receita", f"receita:{a['idAto']}",
                f"{data_iso(a.get('dataPublicacao'))} {t} {a.get('numeroAto')}/{a.get('anoAto')}: {texto_html(a.get('ementa'))[:220]}",
                RECEITA_VIEW.format(id=a["idAto"]), {"idAto": a["idAto"], "data": data_iso(a.get("dataPublicacao"))})

    print("== Senado (dados abertos): ECs, LCs, Leis, MPs, Decretos e Resoluções do Senado ligados à reforma")
    hoje = datetime.date.today()
    anos = [hoje.year] + ([hoje.year - 1] if hoje.month == 1 else [])
    for tipo in SENADO_PREFIXO:
        for ano in anos:
            try:
                d = json.loads(baixar(SENADO_LISTA.format(tipo=tipo, ano=ano), headers={"Accept": "application/json"}))
            except Exception as e:  # noqa: BLE001
                print("  erro", tipo, ano, e)
                add("erro", f"erro:senado:{tipo}:{ano}", f"falha ao consultar o Senado ({tipo} {ano}): {e}", "")
                continue
            docs = (d.get("ListaDocumento", {}).get("documentos") or {})
            docs = docs.get("documento", []) if isinstance(docs, dict) else []
            if isinstance(docs, dict):
                docs = [docs]
            for x in docs:
                num = re.sub(r"\D", "", x.get("numero") or "")
                if not num:
                    continue
                id_prov = f"{SENADO_PREFIXO[tipo]}-{int(num)}-{ano}"
                if any(i == id_prov or i.startswith(id_prov + "-") for i in ids_txt):
                    continue
                ementa = x.get("ementa") or ""
                # ECs e LCs são poucas e de alto impacto: listar todas; demais tipos só com termos da reforma
                if tipo not in ("EMC", "LCP") and not RE_REFORMA.search(ementa):
                    continue
                busca = ("https://www.camara.leg.br/legislacao/busca?geral=&numero=" + num + f"&ano={ano}&tipo="
                         + urllib.parse.quote(SENADO_CAMARA[tipo]))
                add("senado", f"senado:{tipo}-{int(num)}-{ano}", f"{x.get('normaNome')}: {ementa[:260]}", busca,
                    {"tipo": tipo, "numero": int(num), "ano": ano, "id_sugerido": id_prov,
                     "casa_termo_reforma": bool(RE_REFORMA.search(ementa))})

    print("== Câmara: normas relacionadas ('Vide Norma(s)') citadas nos textos já baixados e ausentes do catálogo")
    for it in catalogo:
        pth = os.path.join(DIR_LEG, it["categoria"], it["id"] + ".md")
        if not os.path.exists(pth):
            continue
        conteudo = open(pth, encoding="utf-8").read()
        cab = conteudo.split("---", 2)[1] if conteudo.startswith("---") else ""
        for ln in cab.splitlines():
            m = re.search(r"(Decreto|Lei Complementar|Lei|Medida Provisória|Resolução do Senado Federal|Emenda Constitucional) nº (\d+)[^\d].*?de (\d{4})", ln)
            if not (ln.strip().startswith("- ") and m):
                continue
            pref = {"Decreto": "decreto", "Lei Complementar": "lc", "Lei": "lei", "Medida Provisória": "mp",
                    "Resolução do Senado Federal": "resolucao-senado", "Emenda Constitucional": "ec"}[m.group(1)]
            id_prov = f"{pref}-{int(m.group(2))}-{m.group(3)}"
            if any(i == id_prov or i.startswith(id_prov + "-") for i in ids_txt):
                continue
            add("camara-vide", f"vide:{id_prov}", f"[{it['id']}] {ln.strip()[2:][:220]}", "", {"id_sugerido": id_prov})

    for n in novidades:
        print(f"  [{n['fonte']}] {n['descricao']}" + (f" -> {n['link']}" if n["link"] else ""))
    if not novidades:
        print("  nenhuma novidade fora do catálogo/ignorados")
    salvar(saida_json or NOVIDADES, json.dumps({"gerado_em": datetime.datetime.now().isoformat(timespec="seconds"),
                                                "total": len(novidades), "novidades": novidades},
                                               ensure_ascii=False, indent=1))
    return novidades


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--so", nargs="*", help="processar apenas estes ids do catálogo")
    ap.add_argument("--descobrir", action="store_true", help="listar atos novos fora do catálogo")
    ap.add_argument("--json", help="com --descobrir: arquivo de saída (padrão scripts/novidades.json)")
    ap.add_argument("--forcar", action="store_true", help="regravar os textos mesmo sem mudança (após alterar a conversão)")
    args = ap.parse_args()
    global FORCAR
    FORCAR = args.forcar
    catalogo = json.load(open(CATALOGO, encoding="utf-8"))["itens"]
    if args.descobrir:
        descobrir(catalogo, args.json)
        return
    resultados, falhas, alterados = {}, [], []
    alvo = [it for it in catalogo if not args.so or it["id"] in args.so]
    estado_p = os.path.join(ROOT, "scripts", "estado.json")
    estado = json.load(open(estado_p, encoding="utf-8")) if os.path.exists(estado_p) else {}
    for it in alvo:
        try:
            destino, extra, mudou = processar(it)
            resultados[it["id"]] = extra
            estado[it["id"]] = {k: v for k, v in extra.items() if k in ("situacao_camara", "vigente", "url_fonte", "titulo_gerado")}
            if mudou:
                alterados.append(it["id"])
            print(f"ok   {it['id']:<45} {os.path.getsize(destino):>9} bytes" + ("  [NOVO/ALTERADO]" if mudou else ""))
        except Exception as e:  # noqa: BLE001
            falhas.append((it["id"], str(e)))
            print(f"FALHA {it['id']}: {e}", file=sys.stderr)
    for k, v in estado.items():
        resultados.setdefault(k, v)
    salvar_se_mudou(estado_p, json.dumps(estado, ensure_ascii=False, indent=1))
    gerar_indice(catalogo, resultados)
    gerar_sumario(catalogo)
    print(f"\n{len(alvo) - len(falhas)} ok, {len(falhas)} falhas, {len(alterados)} textos novos ou alterados")
    for a in alterados:
        print("  * alterado:", a)
    for f in falhas:
        print("  -", *f)
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
