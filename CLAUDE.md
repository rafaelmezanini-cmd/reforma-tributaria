# Repositório de Legislação da Reforma Tributária — instruções para o Claude

Este repositório reúne o **texto integral** da legislação da Reforma Tributária do consumo
(EC 132/2023, EC 143/2026, LC 214/2025, LC 227/2026, LC 242/2026, Lei 15.588/2026 (Imposto Seletivo), regulamentos da CBS e do IBS, atos do Comitê Gestor,
atos conjuntos RFB/CGIBS, resolução do Senado com a alíquota de referência, portarias etc.), convertido
para Markdown e pesquisável. É atualizado por uma rotina diária (ver "Atualização" e `ATUALIZACOES.md`).

## Regra principal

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
   - CBS → Regulamento da CBS (Decreto 12.955/2026, **texto consolidado** pela Câmara; alterado pelos
     Decretos 13.075, 13.133 e 13.194/2026 — veja `texto_atualizado_pela_camara_em` no cabeçalho).
   - IBS → Regulamento do IBS (Resolução CGIBS nº 6/2026, **texto original, não consolidado**). Confira
     sempre as alterações das Resoluções CGIBS nº 13/2026 (art. 617) e nº 23/2026 (alterações amplas de
     02/12/2026, espelhando o Decreto 13.194 na CBS).
   - Os regulamentos indicam entre parênteses o dispositivo da LC 214 que regulamentam
     (ex.: "(Art. 57, § 9º, da LC 214/2025)") — use isso para cruzar lei × regulamento.
   - Prazos/cronogramas de documentos fiscais e obrigações → Atos Conjuntos RFB/CGIBS (pasta 07),
     especialmente nº 1/2025, nº 4/2026, nº 7/2026 (que alterou o nº 4) e nº 12/2026 (regras de emissão
     dos 18 documentos fiscais eletrônicos). Outros: nº 9 (PNCT 2027), nº 10 (remessas internacionais/RTS),
     nº 11 (valor de mercado de imóveis — redutor de ajuste), nº 13 (atualização pelo IPCA),
     nº 14 (fatores de redução/margens presumidas na importação de serviços financeiros) e
     **nº 15 (prazos de recolhimento da CBS e do IBS de janeiro a outubro de 2027 e saldo estimado)**,
     nº 16 (retorno de bens ao País/consignação), nº 17 (drawback-suspensão), nº 18 (transferência de bens do Reporto),
     nº 19 (taxas que integram a base da CBS/IBS na importação de bens materiais), nº 20 (alocação de créditos na
     incorporação imobiliária e no parcelamento do solo), nº 21 (recálculo quando o redutor de ajuste usou valor
     estimado), nº 22 (laudo PcD/TEA e redução a zero na compra de automóveis), nº 23 (seguros: receitas financeiras
     de ativos garantidores de provisões técnicas na base de cálculo), nº 24 (habilitação para suspensão: comercial
     exportadora e agropecuários in natura para industrialização destinada à exportação), nº 25 (percentuais sobre o
     valor de referência de imóveis para o valor de mercado em locação/cessão/direitos reais), nº 26 (suspensão na nafta
     e outros hidrocarbonetos para centrais petroquímicas) e **nº 27 (altera o nº 4: condomínios, locações, bens
     imateriais da alínea "e" e Simples Nacional não optante do regime regular passam a emitir os DF-e em 1º/3/2027)**,
     **nº 28 (estende o PNCT do AC 5 a 1º/1–28/2/2027, enquanto durar a decisão do STF; prazo de retificação até
     28/2/2027)** e **nº 29 (alíquotas da CBS e do IBS em 2027: CBS = alíquota da lei específica ou, sem ela, 10,5% da
     Res. Senado 61 menos 0,1 p.p. (10,4%); IBS 0,05% estadual + 0,05% municipal; alíquotas agregadas de serviços
     financeiros, FGTS, incorporação, parcelamento do solo e locação; redutor de 39,7% nas compras governamentais)**, **nº 30 (efeitos da decisão do STF: datas e prazos deslocados para
     28/2 e 1º/3/2027)**, nº 31 (conversão do volume de combustíveis líquidos a 20 °C), nº 32 (pagamento postergado da
     CBS/IBS na importação por OEA) e nº 33 (pagamento da CBS/IBS em remessas internacionais via Correios/courier).
   - **LC 242/2026** (efeitos em 1º/1/2027, art. 8º, II) alterou a LC 214: art. 10-A (alíquota da passagem aérea
     fixada na emissão do bilhete), art. 12, § 8º, e art. 80, § 1º, III (transporte internacional de passageiros),
     art. 170, § 2º (novos percentuais de crédito presumido de resíduos sólidos; CBS 9,5% a partir de 2027),
     art. 170-A (diferimento para coletores incentivados), arts. 283, parágrafo único, 284 e 287 (aviação regional).
     **Atenção:** em 22/12/2026 o texto consolidado da LC 214 na Câmara só trazia "(Vide Lei Complementar nº 242...)"
     nesses pontos, sem a nova redação; leia a redação em `legislacao/02-leis-complementares/lc-242-2026.md` (art. 3º).
   - Interpretação uniforme da legislação comum do IBS e da CBS → Comitê de Harmonização das Administrações Tributárias
     (LC 214, arts. 319 a 321; instalado pela Resolução CHAT nº 1/2026, pasta 07, com o Regimento Interno no Anexo Único).
   - Compensação e uso de créditos da CBS → LC 214 (arts. 27, 45, 53 e 378), LC 239/2026, IN RFB 2.355/2026 e
     Parecer Cosit nº 23/2026 (pasta 10: débitos e créditos da CBS não se compensam com outros tributos federais).
   - Alíquota de referência da CBS para 2027 → Resolução do Senado Federal nº 61/2026 (pasta 13); alíquotas efetivas
     da CBS e do IBS em 2027 → Ato Conjunto RFB/CGIBS nº 29/2026 (pasta 07).
   - Imposto Seletivo em 2027 → **Lei 15.588/2026, Capítulo IV (arts. 17 a 34) e Anexos I a VI** (Regime de
     Implementação Gradual; efeitos a partir de 2/2/2027 — art. 40, III), que incorporou a MP 1.399/2026; e
     ADCT, arts. 126 e 126-A (redação da EC 143/2026: o IS só é cobrado quando produzirem efeito essas alíquotas;
     até lá continua o IPI sobre esses produtos).
   - Crédito presumido em 2027 (percentuais) → Portarias Conjuntas MF/CGIBS nº 16/2026 (transportador autônomo de
     carga) e nº 17/2026 (produtor rural e produtor rural integrado), pasta 09.
   - Listas que dão direito a alíquota reduzida ou zero → Portaria Conjunta MF/CGIBS nº 19/2026 (revisão da lista de
     insumos para defensivos agropecuários, redução de 60%, Anexo IX da LC 214; Decreto 12.955/Res. CGIBS 6, art. 213,
     § 2º, II) e nº 20/2026 (lista de 875 medicamentos com alíquota zero, por princípio ativo, destinação, NCM e
     registro na Anvisa; Decreto 12.955/Res. CGIBS 6, art. 222), pasta 09. Confira nelas o item antes de afirmar o
     benefício.
5. **Verifique vigência e alterações**: os textos consolidados da Câmara trazem anotações como
   "(Redação dada pela Lei Complementar nº 227, de 13/1/2026)", "(Revogado pela ...)",
   "(Parágrafo acrescido pela ...)". Atente para datas de produção de efeitos
   (LC 214, art. 544; ADCT, arts. 124 a 138; Regulamento do IBS, art. 617; Regulamento da CBS, arts. finais).
   Na CF e no ADCT, o campo `atualizado_ate_ec` diz até qual emenda o texto da Câmara está consolidado
   (desde 18/12/2026, até a EC 143/2026); emendas posteriores a esse número ficam em arquivo próprio.
6. **Hierarquia**: CF/ADCT (EC 132, EC 143) > Lei Complementar (LC 214, alterada pelas LC 227, 235, 239 e 242) >
   Lei ordinária (alíquotas do IS — Lei 15.588/2026) / Medida Provisória > Resolução do Senado (alíquotas de
   referência) / Decreto / Resolução CGIBS >
   Atos Conjuntos, Portarias, INs.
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
  01-constituicao/            CF/88 e ADCT atualizados (até a EC 143), EC 132/2023, EC 143/2026
  02-leis-complementares/     LC 214/2025 (consolidada), LC 227/2026 (consolidada), LC 235/2026, LC 239/2026, LC 242/2026
  02-leis-ordinarias/         Lei 15.588/2026 (Imposto Seletivo 2027; texto original do Senado, com anexos e retificação)
  03-medidas-provisorias/     MP 1.399/2026 (Imposto Seletivo 2027; incorporada à Lei 15.588/2026)
  04-decretos/                Decreto 12.955/2026 (Regulamento da CBS, consolidado), 13.075, 13.133, 13.140, 13.194
  05-cgibs-resolucoes/        Resoluções CGIBS nº 1 a 26/2026 (nº 6 = Regulamento do IBS; nº 13 e 23 o alteram)
  06-cgibs-portarias/         Portarias CGIBS nº 1 a 15/2026
  07-atos-conjuntos-rfb-cgibs/  Atos Conjuntos nº 1/2025 e 2 a 33/2026; Resolução CHAT nº 1/2026 (instala o Comitê de
                              Harmonização das Administrações Tributárias e aprova o Regimento Interno)
  08-atos-tecnicos-conjuntos/   Atos Técnicos Conjuntos nº 1 a 18/2026 (nº 17 = documentação técnica da Plataforma Pública do Split Payment;
                              nº 18 = DeRE versão 1.4.1)
  09-ministerio-da-fazenda/   Portarias MF, Portarias Conjuntas MF/CGIBS (nº 19 = defensivos; nº 20 = medicamentos com
                              alíquota zero) e Portaria Conjunta STN/RFB 18/2026 (Siafi)
  10-receita-federal/         Portarias RFB, INs, ADIs e Parecer Cosit ligados à reforma
  11-simples-nacional/        Resoluções CGSN 186, 190, 192, 194, 196, 199 e 200/2026 (opção pelo regime regular do IBS/CBS;
                              IBS/CBS no PGDAS-D e na apuração assistida; tabelas de 2027-2028 e de 2029; nº 200 =
                              suspensão de 1º/1 a 28/2/2027 por causa do adiamento)
  12-guias-orientativos/      Guia do CGIBS (não normativo)
  13-senado-federal/          Resolução do Senado nº 61/2026 (alíquota de referência da CBS para 2027)
  14-stf-e-comunicados-oficiais/  adiamento para 1º/3/2027 (STF, ADIs 8.053 e 8.071): comunicado conjunto RFB/CGIBS,
                              notas da PGFN e da AGU (gov.br; não normativos)
  90-correlatas/              LC 123/2006, LC 225/2026, LC 236/2026, Lei 15.270/2025 (IR)
originais/                    arquivos baixados (HTML/PDF/JSON) — fonte da conversão
scripts/catalogo.json         lista de normas (o que baixar e de onde)
scripts/atualizar.py          baixa/atualiza e converte tudo; gera INDICE.md e SUMARIO.md
scripts/rotina_diaria.sh      rotina diária (descoberta + atualização + pacotes)
scripts/ignorados.json        atos já analisados e deixados de fora (não reaparecem na descoberta)
ATUALIZACOES.md               histórico das atualizações (o que entrou/mudou em cada data)
```

Cada `.md` começa com um cabeçalho YAML: título, ementa, `url_fonte`, tipo de texto
(consolidado ou original), data de atualização na Câmara, situação e normas relacionadas.

## Atualização

```bash
bash scripts/rotina_diaria.sh                 # rotina diária completa (descoberta + atualização + pacotes)
python3 -I scripts/atualizar.py --descobrir   # lista atos novos (CGIBS, Receita, Senado, "vide" da Câmara)
python3 -I scripts/atualizar.py               # baixa e reconverte tudo do catálogo (só regrava o que mudou)
python3 -I scripts/atualizar.py --so lc-214-2025   # só uma norma
```

Para incluir uma norma nova, acrescente um item em `scripts/catalogo.json` (fontes: `camara`,
`camara_cf`, `url_html`, `cgibs_pdf`, `receita`, `senado` (texto original do Senado, para normas que a
Câmara ainda não indexou); `govbr` (nota/comunicado oficial de www.gov.br); atos da Receita aceitam `"retificacoes": [idAto]` e `"pdf_cgibs"` — se o
visualizador da Receita estiver fora do ar, um ato novo entra provisoriamente com o texto do PDF do DOU publicado
pelo CGIBS (`tipo_texto: "provisório..."`) e é substituído na próxima execução com a Receita no ar) e
rode o script. Item analisado e deixado de fora: registre a chave em `scripts/ignorados.json`.
Registre cada atualização em `ATUALIZACOES.md`. Hosts usados: www2.camara.leg.br,
www.camara.leg.br, cgibs.gov.br, normas.receita.fazenda.gov.br, normasinternet2.receita.fazenda.gov.br,
legis.senado.leg.br, www.gov.br. (O Planalto e o DOU bloqueiam acesso de fora do Brasil; por isso a fonte
principal das leis e decretos é o texto da Câmara dos Deputados.)
