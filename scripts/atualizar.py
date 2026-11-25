#!/usr/bin/env python3
"""
Baixa e converte para Markdown toda a legislação listada em scripts/catalogo.json.

Uso (a partir da raiz do repositório):
    python3 -I scripts/atualizar.py              # baixa/atualiza tudo
    python3 -I scripts/atualizar.py --so lc-214-2025 decreto-12955-2026
    python3 -I scripts/atualizar.py --descobrir  # lista atos novos no CGIBS/Receita ainda fora do catálogo

Fontes:
  camara    -> Câmara dos Deputados (LegIn): usa o "Texto Atualizado" (consolidado) quando existir
  url_html  -> HTML direto (ex.: Constituição atualizada da Câmara)
  cgibs_pdf -> PDF do portal cgibs.gov.br (convertido com pdftotext)
  receita   -> Sistema de Normas da Receita Federal (texto vigente/compilado via API pública)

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
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOGO = os.path.join(ROOT, "scripts", "catalogo.json")
DIR_LEG = os.path.join(ROOT, "legislacao")
DIR_ORIG = os.path.join(ROOT, "originais")
UA = "Mozilla/5.0 (X11; Linux x86_64) reforma-tributaria-repo/1.0"
HOJE = datetime.date.today().isoformat()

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
        except Exception as e:  # noqa: BLE001
            ult = e
            time.sleep(2 * (i + 1))
    raise RuntimeError(f"falha ao baixar {url}: {ult}")


def salvar(caminho, conteudo):
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    modo = "wb" if isinstance(conteudo, bytes) else "w"
    with open(caminho, modo, **({} if modo == "wb" else {"encoding": "utf-8"})) as f:
        f.write(conteudo)


def texto_html(fragmento):
    t = re.sub(r"<br\s*/?>", "\n", fragmento or "", flags=re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = htmlmod.unescape(t)
    return re.sub(r"[ \t\u00a0]+", " ", t).strip()


RE_TITULO = re.compile(r"^(LIVRO|T[ÍI]TULO|CAP[ÍI]TULO|SE[ÇC][ÃA]O|Se[çc][ãa]o|SUBSE[ÇC][ÃA]O|Subse[çc][ãa]o|ANEXO|Anexo)\s+([IVXLCDM]+|[ÚU]NICO|[ÚU]nica|[0-9]+)\b")
NIVEL = {"LIVRO": "##", "TÍTULO": "###", "TITULO": "###", "CAPÍTULO": "####", "CAPITULO": "####",
         "SEÇÃO": "#####", "SECAO": "#####", "SUBSEÇÃO": "######", "SUBSECAO": "######", "ANEXO": "##"}


def marcar_titulos(linhas):
    """Transforma LIVRO/TÍTULO/CAPÍTULO/Seção/Anexo em cabeçalhos Markdown (facilita navegação e busca)."""
    out = []
    for ln in linhas:
        s = ln.strip().strip("*").strip()
        m = RE_TITULO.match(s)
        if m and len(s) < 220 and not s.endswith(";") and "......" not in s:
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


def simplificar_tabelas(s):
    """Expande células mescladas (rowspan/colspan) e reduz cada célula a texto simples,
    para que o pandoc gere tabelas Markdown em vez de '[TABLE]'."""
    try:
        from bs4 import BeautifulSoup
    except Exception:  # noqa: BLE001
        return s
    sopa = BeautifulSoup(s, "html.parser")
    for tab in reversed(sopa.find_all("table")):
        grade, pend = [], {}
        for tr in tab.find_all("tr"):
            if tr.find_parent("table") is not tab:
                continue
            linha, col = [], 0
            celulas = [c for c in tr.find_all(["td", "th"]) if c.find_parent("tr") is tr]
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
        if not grade:
            tab.decompose()
            continue
        n = max(len(l) for l in grade)
        nova = sopa.new_tag("table")
        for i, l in enumerate(grade):
            tr = sopa.new_tag("tr")
            for x in l + [""] * (n - len(l)):
                td = sopa.new_tag("th" if i == 0 else "td")
                td.string = x
                tr.append(td)
            nova.append(tr)
        tab.replace_with(nova)
    return str(sopa)


def html_para_md(html_bytes):
    s = html_bytes.decode("utf-8", "ignore") if isinstance(html_bytes, bytes) else html_bytes
    m = re.search(r'name="changed" content="([^"]+)"', s)
    atualizado = m.group(1)[:10] if m else None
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
        return rotulo + pdf_para_md(base + ".pdf")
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


def receita_md(id_ato):
    dados = None
    for visao in ("vigente", "multivigente", "original"):
        try:
            dados = json.loads(baixar(RECEITA_API.format(id=id_ato, visao=visao)))
            if dados.get("outrosSegmentos") or dados.get("ementas"):
                break
        except Exception:  # noqa: BLE001
            continue
    if not dados:
        raise RuntimeError(f"ato {id_ato} indisponível na Receita")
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
    elif fonte == "receita":
        md, meta, dados = receita_md(item["idAto"])
        salvar(os.path.join(DIR_ORIG, "receita", f"{item['id']}.json"), json.dumps(dados, ensure_ascii=False))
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
    else:
        raise RuntimeError(f"fonte desconhecida: {fonte}")
    salvar(destino, cabecalho(item, extra) + md)
    return destino, extra


def gerar_indice(catalogo, resultados):
    linhas = [
        "# Índice da legislação da Reforma Tributária",
        "",
        f"Gerado automaticamente por `scripts/atualizar.py` em {HOJE}. Total: {len(catalogo)} normas.",
        "",
        "Legenda de fontes: **Câmara** = texto consolidado da Câmara dos Deputados (LegIn); **CGIBS** = PDF oficial do Comitê Gestor do IBS; **Receita** = Sistema de Normas da RFB (texto vigente/compilado).",
        "",
    ]
    nomes = {
        "01-constituicao": "Constituição e Emenda Constitucional",
        "02-leis-complementares": "Leis Complementares",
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
        "90-correlatas": "Legislação correlata",
    }
    rotulo = {"camara": "Câmara", "url_html": "Câmara", "cgibs_pdf": "CGIBS", "receita": "Receita"}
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
        linhas.append(f"| {it['titulo']} | [{it['id']}.md]({arq}) | [{rotulo.get(it['fonte'], it['fonte'])}]({url}) | {sit} |")
    salvar(os.path.join(ROOT, "INDICE.md"), "\n".join(linhas) + "\n")


SUMARIO_IDS = ["lc-214-2025", "lc-227-2026", "mp-1399-2026", "decreto-12955-2026",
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
    salvar(os.path.join(ROOT, "SUMARIO.md"), "\n".join(out) + "\n")


# ----------------------------------------------------------------------------- descoberta de atos novos
def descobrir(catalogo):
    urls_cat = {it.get("url") for it in catalogo} | {it.get("pdf_cgibs") for it in catalogo}
    ids_cat = {it.get("idAto") for it in catalogo}
    print("== CGIBS: PDFs publicados que não estão no catálogo")
    for pag in ("resolucoes", "regulamentos", "atos-conjuntos", "atos-tecnicos-conjuntos", "portarias", "guia-orientativo-pdf"):
        try:
            s = baixar(f"https://cgibs.gov.br/{pag}").decode("utf-8", "ignore")
        except Exception as e:  # noqa: BLE001
            print("  erro", pag, e)
            continue
        for href, txt in re.findall(r'<a[^>]+href="(/upload/arquivos/[^"]+\.pdf)"[^>]*>(.*?)</a>', s, flags=re.S):
            u = "https://cgibs.gov.br" + href
            if u not in urls_cat:
                print(f"  [{pag}] {texto_html(txt)[:120]} -> {u}")
    print("== Receita Federal: atos com termos da reforma que não estão no catálogo")
    termos = ['"Contribuição Social sobre Bens e Serviços"', '"Lei Complementar nº 214"', '"Lei Complementar nº 227"',
              'CGIBS', '"Imposto Seletivo"', '"Decreto nº 12.955"', '"regime regular do IBS"', '"split payment"']
    vistos = set()
    for termo in termos:
        corpo = {"tipoData": "dataPublicacao", "tiposAtosSelecionados": "", "orgaosSelecionados": "", "numeroAto": "",
                 "dataInicio": "", "dataFim": "", "publicado": True, "internet": True, "apenasAtosVigentes": False,
                 "apenasAtosInternos": False, "termo": termo, "refino": {}, "ordenacaoColuna": "dataPublicacao",
                 "ordenacaoDirecao": "desc", "paginacaoPaginaAtual": 1, "paginacaoQuantidadePorPagina": 100}
        try:
            r = json.loads(baixar(RECEITA_BUSCA, data=json.dumps(corpo).encode(),
                                  headers={"Content-Type": "application/json; charset=UTF-8"}))
        except Exception as e:  # noqa: BLE001
            print("  erro", termo, e)
            continue
        for a in r.get("atos", []):
            if a["idAto"] in ids_cat or a["idAto"] in vistos:
                continue
            vistos.add(a["idAto"])
            t = a.get("tipoAto")
            t = t.get("siglaTipoAto") if isinstance(t, dict) else t
            if t in ("SC", "SCI"):  # soluções de consulta: listar à parte se desejar
                continue
            print(f"  {a.get('dataPublicacao','')[:10]} {t} {a.get('numeroAto')}/{a.get('anoAto')} (idAto {a['idAto']}): {texto_html(a.get('ementa'))[:150]}")
    print("== Câmara: normas relacionadas ('Vide Norma(s)') citadas nos textos já baixados — conferir se faltam no catálogo")
    for it in catalogo:
        p = os.path.join(DIR_LEG, it["categoria"], it["id"] + ".md")
        if not os.path.exists(p):
            continue
        cab = open(p, encoding="utf-8").read().split("---", 2)[1] if open(p, encoding="utf-8").read().startswith("---") else ""
        for ln in cab.splitlines():
            if ln.strip().startswith("- ") and re.search(r"(Decreto|Lei|Medida|Resolução|Portaria) n", ln):
                print(f"  [{it['id']}] {ln.strip()[2:][:200]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--so", nargs="*", help="processar apenas estes ids do catálogo")
    ap.add_argument("--descobrir", action="store_true", help="listar atos novos fora do catálogo")
    args = ap.parse_args()
    catalogo = json.load(open(CATALOGO, encoding="utf-8"))["itens"]
    if args.descobrir:
        descobrir(catalogo)
        return
    resultados, falhas = {}, []
    alvo = [it for it in catalogo if not args.so or it["id"] in args.so]
    estado_p = os.path.join(ROOT, "scripts", "estado.json")
    estado = json.load(open(estado_p, encoding="utf-8")) if os.path.exists(estado_p) else {}
    for it in alvo:
        try:
            destino, extra = processar(it)
            resultados[it["id"]] = extra
            estado[it["id"]] = {k: v for k, v in extra.items() if k in ("situacao_camara", "vigente", "url_fonte")}
            print(f"ok   {it['id']:<45} {os.path.getsize(destino):>9} bytes")
        except Exception as e:  # noqa: BLE001
            falhas.append((it["id"], str(e)))
            print(f"FALHA {it['id']}: {e}", file=sys.stderr)
    for k, v in estado.items():
        resultados.setdefault(k, v)
    salvar(estado_p, json.dumps(estado, ensure_ascii=False, indent=1))
    gerar_indice(catalogo, resultados)
    gerar_sumario(catalogo)
    print(f"\n{len(alvo) - len(falhas)} ok, {len(falhas)} falhas")
    for f in falhas:
        print("  -", *f)
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
