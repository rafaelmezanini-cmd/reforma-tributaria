# Legislação da Reforma Tributária (IBS, CBS e Imposto Seletivo)

Repositório com o **texto integral** da legislação da Reforma Tributária do consumo, baixado
das fontes oficiais e convertido para Markdown pesquisável — feito para servir de base de
consulta ao Claude (ver `CLAUDE.md` e a skill em `.claude/skills/reforma-tributaria/`).

- **Índice completo:** [`INDICE.md`](INDICE.md)
- **Sumário estrutural** (Livros/Títulos/Capítulos/Seções → artigos): [`SUMARIO.md`](SUMARIO.md)
- **Textos:** pasta [`legislacao/`](legislacao/) · **Originais (HTML/PDF/JSON):** pasta [`originais/`](originais/)

## Principais normas

| Norma | Conteúdo |
|---|---|
| EC 132/2023 | Reforma do Sistema Tributário Nacional (arts. 153, VIII; 156-A; 156-B; 195, V da CF; arts. 124–138 do ADCT) |
| LC 214/2025 (consolidada) | Institui IBS, CBS e Imposto Seletivo |
| LC 227/2026 (consolidada) | Comitê Gestor do IBS, processo administrativo do IBS, distribuição da arrecadação; altera a LC 214 |
| LC 235/2026 | Altera os arts. 82 e 174 da LC 214 |
| MP 1.399/2026 | Alíquotas do Imposto Seletivo para 2027 (em tramitação) |
| Decreto 12.955/2026 (consolidado) | Regulamento da CBS (alterado pelos Decretos 13.075/2026 e 13.133/2026) |
| Resolução CGIBS 6/2026 | Regulamento do IBS (art. 617 alterado pela Resolução CGIBS 13/2026) |
| Atos Conjuntos RFB/CGIBS 1/2025 a 8/2026 | Obrigações acessórias 2026, cronograma dos DF-e, cadastro, conformidade |
| Atos Técnicos Conjuntos 1 a 12/2026 | Notas técnicas dos DF-e, split payment, DeRE, Duimp etc. |
| Portarias MF/CGIBS, MF, RFB; Resoluções CGSN | Metodologia de alíquotas, CBS sobre combustíveis, piloto RTC-CBS, Simples Nacional |

## Fontes

- Câmara dos Deputados — Legislação Informatizada (LegIn): textos **consolidados/atualizados** de
  Constituição, EC, LCs, MP e decretos (com anotações "Redação dada por…", "Revogado por…").
- Comitê Gestor do IBS — [cgibs.gov.br](https://cgibs.gov.br): resoluções, portarias, regulamento do IBS, guias.
- Receita Federal — [Sistema de Normas](https://normas.receita.fazenda.gov.br): atos conjuntos, atos técnicos,
  portarias MF/RFB, INs, resoluções CGSN (texto vigente/compilado, inclusive anexos).
- Senado Federal — API de dados abertos (`legis.senado.leg.br`) usada para varrer normas federais.

> Os textos são reproduções para consulta. Para efeitos legais, prevalece a publicação oficial no
> Diário Oficial da União (links em `url_fonte` no cabeçalho de cada arquivo).

## Atualizar

Requisitos: `python3`, `pandoc`, `pdftotext` (poppler-utils), `python3-bs4`, `markdownify`.

```bash
python3 -I scripts/atualizar.py --descobrir   # procura atos novos no CGIBS e na Receita
python3 -I scripts/atualizar.py               # baixa e reconverte tudo
```

Novas normas: acrescente ao `scripts/catalogo.json` e rode o script. Para usar como skill no
claude.ai, gere o pacote com `bash scripts/empacotar_skill.sh` e envie o `.zip` na área de
Skills das configurações do claude.ai.
