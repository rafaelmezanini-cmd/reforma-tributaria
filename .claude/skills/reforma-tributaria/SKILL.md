---
name: reforma-tributaria
description: Consulta a legislação oficial da Reforma Tributária do consumo (EC 132/2023, LC 214/2025, LC 227/2026, LC 235/2026, MP 1.399/2026, Regulamento da CBS - Decreto 12.955/2026, Regulamento do IBS - Resolução CGIBS 6/2026, resoluções e portarias do Comitê Gestor, atos conjuntos RFB/CGIBS, portarias MF/RFB, resoluções CGSN). Use SEMPRE que o usuário perguntar sobre reforma tributária, IBS, CBS, Imposto Seletivo, Comitê Gestor/CGIBS, split payment, créditos, alíquotas, reduções de alíquota, regimes diferenciados ou específicos, Simples Nacional no IBS/CBS, cashback/devolução personalizada, transição 2026-2033, documentos fiscais (NF-e, NFS-e etc.) com IBS/CBS, obrigações acessórias, compensação de benefícios de ICMS ou qualquer dispositivo dessas normas. As respostas devem ser fundamentadas nos textos e citar artigo e norma.
---

# Consulta à legislação da Reforma Tributária

Os caminhos abaixo são relativos à raiz do repositório `reforma-tributaria` (ou à pasta desta
skill, quando instalada como pacote): `INDICE.md`, `SUMARIO.md` e a pasta `legislacao/`.

## Procedimento obrigatório

1. **Identifique as normas pertinentes** em `INDICE.md` (todas as normas, com arquivo e situação)
   e a divisão/artigo em `SUMARIO.md` (estrutura das normas principais com o artigo inicial e a
   linha do arquivo).
2. **Busque o texto**: `rg -n -i "<termo>" legislacao/` ou, para um artigo específico,
   `rg -n "^Art\. 31\." legislacao/02-leis-complementares/lc-214-2025.md`; depois leia o
   artigo inteiro (caput, parágrafos, incisos, alíneas) com Read usando o `offset` da linha.
3. **Responda citando** norma + dispositivo (ex.: "LC 214/2025, art. 31, § 2º, II"),
   transcrevendo o trecho decisivo quando útil.
4. **Cruze lei e regulamento**:
   - CBS: `legislacao/04-decretos/decreto-12955-2026.md` (consolidado).
   - IBS: `legislacao/05-cgibs-resolucoes/resolucao-cgibs-06-2026-regulamento-ibs.md`
     (+ Resolução CGIBS 13/2026, que alterou o art. 617 — vigência).
   - Os regulamentos trazem entre parênteses o artigo da LC 214 regulamentado, p.ex. "(Art. 64 da LC 214/2025)".
   - Prazos e cronograma de DF-e/obrigações acessórias: `legislacao/07-atos-conjuntos-rfb-cgibs/`
     (AC 1/2025; AC 4/2026 alterado pelo AC 7/2026) e `legislacao/08-atos-tecnicos-conjuntos/`.
   - Imposto Seletivo 2027: `legislacao/03-medidas-provisorias/mp-1399-2026.md` (MP em tramitação).
   - Simples Nacional: LC 214 (alterações à LC 123), `legislacao/11-simples-nacional/` e
     `legislacao/90-correlatas/lc-123-2006-simples-nacional.md`.
5. **Vigência**: observe as anotações "(Redação dada pela ...)", "(Revogado pela ...)",
   "(Acrescido pela ...)" e as regras de produção de efeitos (LC 214, art. 544; ADCT, arts. 124
   a 138; Regulamento do IBS, art. 617; artigos finais do Regulamento da CBS).
6. **Hierarquia**: CF/ADCT > LC > MP > Decreto/Resolução CGIBS > Atos Conjuntos/Portarias/INs.
7. **Não encontrou?** Diga explicitamente que o ponto não consta nos textos do repositório
   (indicando o que foi pesquisado) e que pode haver norma posterior à data-base (`baixado_em`).
   Nunca invente artigos, alíquotas ou datas.

## Formato sugerido da resposta

- Resposta direta (1–3 frases).
- Fundamentação: dispositivos citados, com transcrição curta.
- Regulamentação/operacional (regulamento, atos conjuntos), se houver.
- Observações de vigência/transição e data-base dos textos.
