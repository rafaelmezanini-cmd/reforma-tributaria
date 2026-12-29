#!/usr/bin/env python3
"""
Gera uma versão "para leitura" do repositório, que abre em qualquer computador/celular:
  dist/ReformaTributaria/index.html        -> índice clicável (abre no navegador)
  dist/ReformaTributaria/textos/*.html     -> cada norma em HTML
  dist/ReformaTributaria/pdfs/*.pdf        -> PDFs oficiais com nomes curtos
e os zips dist/ReformaTributaria-textos.zip e dist/ReformaTributaria-PDFs.zip.
Uso: python3 -I scripts/gerar_pacote_leitura.py
"""
import html
import json
import os
import re
import shutil
import subprocess
import urllib.parse
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
PAC = os.path.join(DIST, "ReformaTributaria")

CSS = """
body{font-family:Georgia,'Times New Roman',serif;max-width:900px;margin:0 auto;padding:16px;line-height:1.55;color:#1b1b1b;background:#fff}
h1,h2,h3,h4,h5,h6{font-family:Arial,Helvetica,sans-serif;color:#0b3d6e}
h2{border-bottom:2px solid #0b3d6e;padding-bottom:4px;margin-top:2em}
table{border-collapse:collapse;width:100%;font-size:.9em;margin:1em 0;display:block;overflow-x:auto}
td,th{border:1px solid #bbb;padding:4px 6px;vertical-align:top}th{background:#eef3f8}
.info{font-family:Arial,sans-serif;font-size:.85em;background:#f3f6f9;border:1px solid #cfd8e3;padding:10px 14px;border-radius:6px}
.info b{color:#0b3d6e}a{color:#0b57a4}
.topo{font-family:Arial,sans-serif;font-size:.9em;margin-bottom:12px}
input#f{width:100%;padding:8px;font-size:1em;margin:8px 0 16px;box-sizing:border-box}
li{margin:4px 0}
"""

NOMES = {
    "01-constituicao": "Constituição, ADCT e Emendas Constitucionais (EC 132/2023 e EC 143/2026)",
    "02-leis-complementares": "Leis Complementares",
    "02-leis-ordinarias": "Leis ordinárias (Imposto Seletivo 2027)",
    "03-medidas-provisorias": "Medidas Provisórias",
    "04-decretos": "Decretos (Regulamento da CBS)",
    "05-cgibs-resolucoes": "Resoluções do Comitê Gestor do IBS (nº 6 = Regulamento do IBS)",
    "06-cgibs-portarias": "Portarias do Comitê Gestor do IBS",
    "07-atos-conjuntos-rfb-cgibs": "Atos Conjuntos RFB/CGIBS",
    "08-atos-tecnicos-conjuntos": "Atos Técnicos Conjuntos RFB/CGIBS",
    "09-ministerio-da-fazenda": "Ministério da Fazenda",
    "10-receita-federal": "Receita Federal",
    "11-simples-nacional": "Simples Nacional (CGSN)",
    "12-guias-orientativos": "Guias orientativos (não normativos)",
    "13-senado-federal": "Senado Federal (alíquotas de referência)",
    "14-stf-e-comunicados-oficiais": "STF (adiamento para 1º/3/2027) e comunicados oficiais",
    "90-correlatas": "Legislação correlata",
}


def separar_cabecalho(md):
    meta = {}
    if md.startswith("---\n"):
        fim = md.find("\n---\n", 4)
        bloco, md = md[4:fim], md[fim + 5:]
        chave = None
        for ln in bloco.splitlines():
            m = re.match(r"^([a-z_]+): ?(.*)$", ln)
            if m:
                chave, val = m.group(1), m.group(2)
                meta[chave] = json.loads(val) if val else []
            elif ln.strip().startswith("- ") and chave:
                meta.setdefault(chave, [])
                if isinstance(meta[chave], list):
                    meta[chave].append(json.loads(ln.strip()[2:]))
    return meta, md


def info_html(meta, pdf_rel):
    rot = {"ementa": "Ementa", "tipo_texto": "Tipo de texto", "texto_atualizado_pela_camara_em": "Texto atualizado pela Câmara em",
           "situacao_camara": "Situação", "situacao": "Situação", "publicacao": "Publicação", "nota": "Nota", "baixado_em": "Baixado em"}
    p = []
    for k, r in rot.items():
        if meta.get(k):
            p.append(f"<b>{r}:</b> {html.escape(str(meta[k]))}")
    if meta.get("url_fonte"):
        u = html.escape(meta["url_fonte"])
        p.append(f'<b>Fonte oficial:</b> <a href="{u}">{u}</a>')
    if pdf_rel:
        p.append(f'<b>PDF original:</b> <a href="{pdf_rel}">{os.path.basename(pdf_rel)}</a> (no pacote de PDFs, pasta "pdfs")')
    if meta.get("normas_relacionadas_camara"):
        p.append("<b>Normas relacionadas (Câmara):</b><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in meta["normas_relacionadas_camara"]) + "</ul>")
    return '<div class="info">' + "<br>".join(p) + "</div>"


def main():
    cat = json.load(open(os.path.join(ROOT, "scripts", "catalogo.json"), encoding="utf-8"))["itens"]
    shutil.rmtree(PAC, ignore_errors=True)
    os.makedirs(os.path.join(PAC, "textos"))
    os.makedirs(os.path.join(PAC, "pdfs"))
    entradas = []
    for it in cat:
        md_p = os.path.join(ROOT, "legislacao", it["categoria"], it["id"] + ".md")
        if not os.path.exists(md_p):
            continue
        meta, corpo = separar_cabecalho(open(md_p, encoding="utf-8").read())
        # PDF oficial (CGIBS) com nome curto
        url_pdf = it.get("url") if it["fonte"] == "cgibs_pdf" else it.get("pdf_cgibs")
        pdf_rel = None
        if url_pdf:
            orig = os.path.join(ROOT, "originais", "cgibs", os.path.basename(urllib.parse.urlparse(url_pdf).path))
            if os.path.exists(orig):
                shutil.copy(orig, os.path.join(PAC, "pdfs", it["id"] + ".pdf"))
                pdf_rel = f"../pdfs/{it['id']}.pdf"
        for f in sorted(os.listdir(os.path.join(ROOT, "originais", "camara"))):
            if f.startswith(it["id"] + "-anexo") and f.endswith(".pdf"):
                shutil.copy(os.path.join(ROOT, "originais", "camara", f), os.path.join(PAC, "pdfs", f))
        corpo_html = subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none"], input=corpo,
                                    capture_output=True, text=True, check=True).stdout
        it = dict(it, titulo=meta.get("titulo") or it["titulo"])
        titulo = html.escape(it["titulo"])
        pagina = (f"<!doctype html><html lang=\"pt-BR\"><head><meta charset=\"utf-8\">"
                  f"<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><title>{titulo}</title>"
                  f"<style>{CSS}</style></head><body><div class=\"topo\"><a href=\"../index.html\">&larr; Voltar ao índice</a></div>"
                  f"<h1>{titulo}</h1>{info_html(meta, pdf_rel)}{corpo_html}"
                  f"<div class=\"topo\"><a href=\"../index.html\">&larr; Voltar ao índice</a></div></body></html>")
        open(os.path.join(PAC, "textos", it["id"] + ".html"), "w", encoding="utf-8").write(pagina)
        entradas.append((it, pdf_rel))
    # índice
    partes, atual = [], None
    for it, pdf_rel in entradas:
        if it["categoria"] != atual:
            if atual:
                partes.append("</ul>")
            atual = it["categoria"]
            partes.append(f"<h2>{html.escape(NOMES.get(atual, atual))}</h2><ul>")
        pdf = f' — <a href="{pdf_rel[3:]}">PDF</a>' if pdf_rel else ""
        partes.append(f'<li><a href="textos/{it["id"]}.html">{html.escape(it["titulo"])}</a>{pdf}</li>')
    partes.append("</ul>")
    idx = (f"<!doctype html><html lang=\"pt-BR\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">"
           f"<title>Legislação da Reforma Tributária</title><style>{CSS}</style></head><body>"
           f"<h1>Legislação da Reforma Tributária (IBS, CBS e Imposto Seletivo)</h1>"
           f"<p class=\"info\">{len(entradas)} normas. Clique no nome para abrir o texto integral. "
           f"Dentro de um texto, use <b>Ctrl+F</b> (no celular: \"Buscar na página\") para procurar um artigo ou termo. "
           f"Os links \"PDF\" funcionam quando o pacote de PDFs é extraído na mesma pasta.</p>"
           f"<input id=\"f\" placeholder=\"Filtrar normas (ex.: 214, CGIBS, Simples, combustíveis)\" oninput=\"var q=this.value.toLowerCase();document.querySelectorAll('li').forEach(function(l){{l.style.display=l.textContent.toLowerCase().indexOf(q)>-1?'':'none'}})\">"
           + "".join(partes) + "</body></html>")
    open(os.path.join(PAC, "index.html"), "w", encoding="utf-8").write(idx)
    open(os.path.join(PAC, "LEIA-ME.txt"), "w", encoding="utf-8").write(
        "LEGISLAÇÃO DA REFORMA TRIBUTÁRIA\r\n\r\n"
        "1. Abra o arquivo index.html (duplo clique) - ele abre no navegador.\r\n"
        "2. Clique na norma desejada para ver o texto integral.\r\n"
        "3. Para procurar um artigo ou palavra dentro do texto: Ctrl+F.\r\n"
        "4. Os PDFs oficiais estão na pasta 'pdfs' (pacote ReformaTributaria-PDFs.zip).\r\n"
        "   Extraia os dois pacotes na MESMA pasta para os links 'PDF' funcionarem.\r\n")
    # zips (sem pastas ocultas, caminhos curtos)
    for nome, filtro in (("ReformaTributaria-textos.zip", lambda r: not r.startswith("pdfs")),
                         ("ReformaTributaria-PDFs.zip", lambda r: r.startswith("pdfs"))):
        zp = os.path.join(DIST, nome)
        if os.path.exists(zp):
            os.remove(zp)
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for base, _, arqs in os.walk(PAC):
                for a in sorted(arqs):
                    cam = os.path.join(base, a)
                    rel = os.path.relpath(cam, PAC).replace(os.sep, "/")
                    if filtro(rel):
                        z.write(cam, "ReformaTributaria/" + rel)
        print(nome, os.path.getsize(zp) // 1024, "KB")


if __name__ == "__main__":
    main()
