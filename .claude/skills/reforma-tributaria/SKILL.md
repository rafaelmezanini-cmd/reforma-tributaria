---
name: reforma-tributaria
description: Consulta a legislação oficial da Reforma Tributária do consumo (EC 132/2023, EC 143/2026, LC 214/2025, LC 227/2026, LC 235/2026, LC 239/2026, LC 242/2026, Lei 15.588/2026 (Imposto Seletivo 2027), MP 1.399/2026, Regulamento da CBS - Decreto 12.955/2026 consolidado, Regulamento do IBS - Resolução CGIBS 6/2026 e alterações (Res. 13 e 23/2026), resolução do Senado com a alíquota de referência da CBS 2027, resoluções e portarias do Comitê Gestor, atos conjuntos RFB/CGIBS, portarias MF/RFB, resoluções CGSN; adiamento do início da cobrança para 1º/3/2027 por decisão do STF). Use SEMPRE que o usuário perguntar sobre reforma tributária, IBS, CBS, Imposto Seletivo, Comitê Gestor/CGIBS, split payment, créditos, alíquotas, reduções de alíquota, regimes diferenciados ou específicos, Simples Nacional no IBS/CBS, cashback/devolução personalizada, transição 2026-2033, documentos fiscais (NF-e, NFS-e etc.) com IBS/CBS, obrigações acessórias, compensação de benefícios de ICMS ou qualquer dispositivo dessas normas. As respostas devem ser fundamentadas nos textos e citar artigo e norma.
---

# Consulta à legislação da Reforma Tributária

Os caminhos abaixo são relativos à raiz do repositório `reforma-tributaria` (ou à pasta desta
skill, quando instalada como pacote): `INDICE.md`, `SUMARIO.md` e a pasta `legislacao/`.

**ATENÇÃO — início da cobrança adiado para 1º/3/2027 (decisão do STF de 21/12/2026).** O Min. Dias Toffoli
homologou, *ad referendum* do Plenário (ADIs 8.053 e 8.071; exceto a cláusula 7.2), acordo entre a União, o CGIBS e as
confederações empresariais: **suspensão, de 1º/1 a 28/2/2027, da eficácia das regras constitucionais e legais que
alterariam a tributação**; a cobrança da **CBS**, das **novas alíquotas do IBS** e do **Imposto Seletivo** começa em
**1º/3/2027** (data "excepcional, única e improrrogável", sem reabrir anterioridade). Até 28/2/2027 seguem **PIS/Cofins, IPI
e IOF-Seguros** (inclusive na importação) e as escriturações atuais; ICMS e ISS seguem normalmente. O cronograma dos
documentos fiscais (AC 4, alterado pelos AC 7 e 27) foi mantido, mas o destaque de CBS (10,4%) e IBS (0,1%) a partir de
1º/1/2027 é **teste**, sem recolhimento, até 28/2/2027; o destaque do IS só a partir de 1º/3/2027; o PNCT (AC 5/2026) foi
estendido a 1º/1–28/2/2027 pelo **AC 28/2026**; no Simples Nacional, a **Resolução CGSN 200/2026** suspende de 1º/1 a
28/2/2027 os dispositivos das Res. CGSN 186, 190, 196 e 199 que mudariam a tributação; o **AC 30/2026** manda ler
31/12/2026 e 1º/1/2027 como 28/2/2027 e 1º/3/2027 nos AC 11, 21, 22 e 23 (com exceções no AC 11) e no art. 465 do
Regulamento da CBS / art. 466 do Regulamento do IBS (o saldo a recuperar da fase de teste em 28/2/2027 é desconsiderado
e não é ressarcido), adia para 1º/3/2027 a inscrição obrigatória no CNPJ da pessoa física contribuinte e preserva os
marcos das obrigações acessórias; créditos de PIS/Cofins de jan./fev. de 2027 poderão ser usados na CBS devida a partir de março
(IN a ajustar); cashback a partir de compras de março de 2027. **Os textos legais deste repositório (LC 214, ADCT, Lei
15.588 — cujo art. 40, III, previa o IS em 2/2/2027 —, AC 15 etc.) NÃO foram alterados** e ainda trazem as datas
originais: ao responder sobre datas de início em 2027, aplique o adiamento. Situação: decisão com eficácia imediata; o
referendo no Plenário Virtual foi interrompido em 22/12/2026 por destaque do Min. Flávio Dino (vai ao plenário físico,
data a definir), o que segundo a PGFN/AGU não suspende a decisão. Antes do acordo, em 18/12/2026, o Plenário havia mantido
o início em 1º/1/2027. Fontes na base: `legislacao/14-stf-e-comunicados-oficiais/` (comunicado conjunto RFB/CGIBS com
perguntas e respostas, nota da PGFN e nota da AGU). O texto da decisão do STF não está na base (portal do STF inacessível
daqui). Os atos de ajuste anunciados ("nos próximos dias") entram pela rotina diária.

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
   - CBS: `legislacao/04-decretos/decreto-12955-2026.md` (consolidado pela Câmara, já com os
     Decretos 13.075, 13.133 e 13.194/2026 — conferir `texto_atualizado_pela_camara_em`).
   - IBS: `legislacao/05-cgibs-resolucoes/resolucao-cgibs-06-2026-regulamento-ibs.md` (texto
     original, NÃO consolidado) + alterações: Resolução CGIBS 13/2026 (art. 617 — vigência) e
     Resolução CGIBS 23/2026 (alterações amplas de 02/12/2026). Sempre conferir as duas.
   - Os regulamentos trazem entre parênteses o artigo da LC 214 regulamentado, p.ex. "(Art. 64 da LC 214/2025)".
   - Prazos e cronograma de DF-e/obrigações acessórias: `legislacao/07-atos-conjuntos-rfb-cgibs/`
     (AC 1/2025; AC 4/2026 alterado pelo AC 7/2026; AC 12/2026 = regras de emissão dos 18 DF-e;
     AC 9 = PNCT 2027; AC 10 = remessas internacionais; AC 11 = valor de mercado de imóveis;
     AC 13 = atualização monetária pelo IPCA; AC 14 = fatores de redução na importação de serviços
     financeiros; AC 15 = prazos de recolhimento da CBS/IBS de jan. a out. de 2027 e saldo estimado;
     AC 16 = retorno de bens; AC 17 = drawback; AC 18 = Reporto; AC 19 = taxas na base da importação;
     AC 20 e 21 = incorporação imobiliária/parcelamento do solo (alocação de créditos e recálculo);
     AC 22 = automóveis PcD/TEA; AC 23 = seguros, receitas de ativos garantidores; AC 24 = habilitação
     para suspensão na exportação indireta; AC 25 = valor de mercado de imóveis; AC 26 = suspensão para
     centrais petroquímicas; AC 27 = altera o AC 4, datas de emissão dos DF-e em 1º/3/2027; AC 28 = PNCT estendido
     a 1º/1–28/2/2027; AC 29 = alíquotas da CBS e do IBS em 2027; AC 30 = efeitos da decisão do STF
     (datas deslocadas para 28/2 e 1º/3/2027); AC 31 = combustíveis a 20 °C; AC 32 = OEA na importação; AC 33 = remessas
     internacionais via Correios/courier; na mesma pasta, a Resolução CHAT nº 1/2026, que
     instala o Comitê de Harmonização das Administrações Tributárias)
     e `legislacao/08-atos-tecnicos-conjuntos/`.
   - **LC 242/2026** (efeitos em 1º/1/2027) alterou a LC 214 (arts. 10-A, 12 § 8º, 80 § 1º III, 170 § 2º,
     170-A, 283, 284 e 287 — aviação, transporte internacional, resíduos sólidos). Enquanto o texto
     consolidado da LC 214 trouxer só "(Vide Lei Complementar nº 242...)", leia a nova redação em
     `legislacao/02-leis-complementares/lc-242-2026.md` (art. 3º).
   - Alíquota de referência da CBS 2027: `legislacao/13-senado-federal/resolucao-senado-61-2026.md`; alíquotas
     efetivas da CBS (10,4% sem lei específica) e do IBS (0,05% + 0,05%) em 2027, alíquotas agregadas dos regimes
     específicos e redutor de compras governamentais (39,7%): `legislacao/07-atos-conjuntos-rfb-cgibs/ato-conjunto-rfb-cgibs-29-2026.md`.
   - Imposto Seletivo 2027: `legislacao/02-leis-ordinarias/lei-15588-2026.md` (Capítulo IV, arts. 17
     a 34, e Anexos I a VI; efeitos a partir de 2/2/2027; incorporou a MP 1.399/2026) e ADCT, arts. 126
     e 126-A (redação da EC 143/2026).
   - Percentuais de crédito presumido em 2027: Portarias Conjuntas MF/CGIBS 16 e 17/2026 (pasta 09).
   - Medicamentos com alíquota zero (lista de 875 itens): Portaria Conjunta MF/CGIBS 20/2026; insumos para defensivos
     agropecuários com redução de 60% (revisão da lista): Portaria Conjunta MF/CGIBS 19/2026 (pasta 09).
   - Adiamento para 1º/3/2027 (STF): `legislacao/14-stf-e-comunicados-oficiais/` — o comunicado conjunto
     RFB/CGIBS traz perguntas e respostas sobre DF-e, PNCT, cadastros, sistemas, créditos de PIS/Cofins,
     importação e cashback.
   - Simples Nacional: LC 214 (alterações à LC 123), `legislacao/11-simples-nacional/` (a Res. CGSN 200/2026 suspende,
     de 1º/1 a 28/2/2027, os dispositivos das Res. 186, 190, 196 e 199 que mudariam a tributação) e
     `legislacao/90-correlatas/lc-123-2006-simples-nacional.md`.
5. **Vigência**: observe as anotações "(Redação dada pela ...)", "(Revogado pela ...)",
   "(Acrescido pela ...)" e as regras de produção de efeitos (LC 214, art. 544; ADCT, arts. 124
   a 138; Regulamento do IBS, art. 617; artigos finais do Regulamento da CBS). Na CF/ADCT, o campo
   `atualizado_ate_ec` mostra até qual emenda o texto está consolidado (até a EC 143/2026 desde
   18/12/2026); emendas posteriores ficam em arquivo próprio na pasta `01-constituicao`.
6. **Hierarquia**: CF/ADCT > LC > Lei ordinária/MP > Resolução do Senado/Decreto/Resolução CGIBS > Atos Conjuntos/Portarias/INs.
7. **Não encontrou?** Diga explicitamente que o ponto não consta nos textos do repositório
   (indicando o que foi pesquisado) e que pode haver norma posterior à data-base (`baixado_em`).
   Nunca invente artigos, alíquotas ou datas.

## Formato sugerido da resposta

- Resposta direta (1–3 frases).
- Fundamentação: dispositivos citados, com transcrição curta.
- Regulamentação/operacional (regulamento, atos conjuntos), se houver.
- Observações de vigência/transição e data-base dos textos.
