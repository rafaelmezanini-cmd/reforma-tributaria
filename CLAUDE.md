# Repositório de Legislação da Reforma Tributária — instruções para o Claude

Este repositório reúne o **texto integral** da legislação da Reforma Tributária do consumo
(EC 132/2023, LC 214/2025, LC 227/2026, regulamentos da CBS e do IBS, atos do Comitê Gestor,
atos conjuntos RFB/CGIBS, portarias etc.), convertido para Markdown e pesquisável.

## Regra principal

**Sempre que o usuário perguntar qualquer coisa sobre a reforma tributária** (IBS, CBS, Imposto
Seletivo, Comitê Gestor/CGIBS, split payment, créditos/não cumulatividade, alíquotas, reduções,
regimes diferenciados/específicos, Simples Nacional no novo modelo, cashback/devolução,
transição 2026–2033, documentos fiscais, obrigações acessórias, ZFM, compensação de benefícios
de ICMS etc.), **responda com base nos textos deste repositório**, não de memória:

1. **Localize** a norma e o dispositivo:
   - `INDICE.md` → lista de todas as normas, arquivos e situação.
   - `SUMARIO.md` → estrutura (Livro/Título/Capítulo/Seção) das normas principais, com o artigo
     inicial e a **linha** do arquivo (use como `offset` no Read).
   - Busca textual: `rg -n -i "termo" legislacao/` (ou o Grep tool). Para achar um artigo:
     `rg -n "^Art\. 138\." legislacao/02-leis-complementares/lc-214-2025.md`.
2. **Leia o texto do dispositivo** (artigo inteiro, com parágrafos e incisos) antes de responder.
3. **Cite a fonte** em toda afirmação: norma + artigo/§/inciso (ex.: "LC 214/2025, art. 138, § 1º").
   Transcreva literalmente o trecho decisivo quando ajudar.
4. **Confira a camada regulamentar e operacional** quando for relevante:
   - CBS → Regulamento da CBS (Decreto 12.955/2026, consolidado; alterado pelos Decretos 13.075 e 13.133/2026).
   - IBS → Regulamento do IBS (Resolução CGIBS nº 6/2026; art. 617 alterado pela Resolução CGIBS nº 13/2026).
   - Os regulamentos indicam entre parênteses o dispositivo da LC 214 que regulamentam
     (ex.: "(Art. 57, § 9º, da LC 214/2025)") — use isso para cruzar lei × regulamento.
   - Prazos/cronogramas de documentos fiscais e obrigações → Atos Conjuntos RFB/CGIBS (pasta 07),
     especialmente nº 1/2025, nº 4/2026 e nº 7/2026 (que alterou o nº 4).
   - Imposto Seletivo em 2027 → MP 1.399/2026 (em tramitação — verificar conversão em lei).
5. **Verifique vigência e alterações**: os textos consolidados da Câmara trazem anotações como
   "(Redação dada pela Lei Complementar nº 227, de 13/1/2026)", "(Revogado pela ...)",
   "(Parágrafo acrescido pela ...)". Atente para datas de produção de efeitos
   (LC 214, art. 544; ADCT, arts. 124 a 138; Regulamento do IBS, art. 617; Regulamento da CBS, arts. finais).
6. **Hierarquia**: CF/ADCT (EC 132) > Lei Complementar (LC 214, alterada pelas LC 227 e 235) >
   Medida Provisória > Decreto / Resolução CGIBS > Atos Conjuntos, Portarias, INs.
   Em caso de conflito aparente, aponte-o.
7. **Se a resposta não estiver nos textos** do repositório, diga isso claramente, indique o que
   foi consultado e sugira verificar norma mais recente (ver "Atualização" abaixo). Não invente
   artigos, números ou alíquotas.
8. Informe a **data-base** dos textos (campo `baixado_em` no cabeçalho de cada arquivo) quando a
   pergunta depender de normas recentes. Os textos são reproduções para consulta; para fins
   oficiais, valem as publicações no DOU (links `url_fonte` no cabeçalho).

## Organização

```
legislacao/
  01-constituicao/            CF/88 atualizada, ADCT atualizado, EC 132/2023
  02-leis-complementares/     LC 214/2025 (consolidada), LC 227/2026 (consolidada), LC 235/2026
  03-medidas-provisorias/     MP 1.399/2026 (Imposto Seletivo 2027)
  04-decretos/                Decreto 12.955/2026 (Regulamento da CBS, consolidado), 13.075, 13.133, 13.140
  05-cgibs-resolucoes/        Resoluções CGIBS nº 1 a 20/2026 (nº 6 = Regulamento do IBS)
  06-cgibs-portarias/         Portarias CGIBS nº 1 a 13/2026
  07-atos-conjuntos-rfb-cgibs/  Atos Conjuntos nº 1/2025 e 2 a 8/2026
  08-atos-tecnicos-conjuntos/   Atos Técnicos Conjuntos nº 1 a 12/2026
  09-ministerio-da-fazenda/   Portarias MF e Portarias Conjuntas MF/CGIBS
  10-receita-federal/         Portarias RFB, INs, ADI ligadas à reforma
  11-simples-nacional/        Resoluções CGSN (opção pelo regime regular do IBS/CBS)
  12-guias-orientativos/      Guia do CGIBS (não normativo)
  90-correlatas/              LC 123/2006, LC 225/2026, LC 236/2026, Lei 15.270/2025 (IR)
originais/                    arquivos baixados (HTML/PDF/JSON) — fonte da conversão
scripts/catalogo.json         lista de normas (o que baixar e de onde)
scripts/atualizar.py          baixa/atualiza e converte tudo; gera INDICE.md e SUMARIO.md
```

Cada `.md` começa com um cabeçalho YAML: título, ementa, `url_fonte`, tipo de texto
(consolidado ou original), data de atualização na Câmara, situação e normas relacionadas.

## Atualização

```bash
python3 -I scripts/atualizar.py --descobrir   # lista atos novos no CGIBS/Receita fora do catálogo
python3 -I scripts/atualizar.py               # baixa e reconverte tudo do catálogo
python3 -I scripts/atualizar.py --so lc-214-2025   # só uma norma
```

Para incluir uma norma nova, acrescente um item em `scripts/catalogo.json` (fontes: `camara`,
`url_html`, `cgibs_pdf`, `receita`) e rode o script. Hosts usados: www2.camara.leg.br,
www.camara.leg.br, cgibs.gov.br, normas.receita.fazenda.gov.br, normasinternet2.receita.fazenda.gov.br,
legis.senado.leg.br. (O Planalto e o DOU bloqueiam acesso de fora do Brasil; por isso a fonte
principal das leis e decretos é o texto consolidado da Câmara dos Deputados.)
