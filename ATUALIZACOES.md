# Histórico de atualizações

Registro do que entrou ou mudou no repositório em cada atualização (a mais recente primeiro).
A rotina diária acrescenta uma entrada sempre que algo muda; dias sem novidade não geram entrada.

## 2026-12-15

Atualização de tudo o que foi publicado desde 25/11/2026. São 19 normas novas, e o catálogo passou de 94 para 113.

**Constituição**
- **EC 143/2026** (11/12/2026): altera o art. 126 do ADCT. Revoga as alíneas *a* e *b* do inciso I: em 2027 passa a ser cobrada a CBS, e o Imposto Seletivo só começa quando produzirem efeito as alíquotas do art. 153, § 6º, VI. Acrescenta o art. 126-A, que mantém o IPI sobre os produtos sujeitos ao IS até esse momento. Trata também de outros temas, como transparência remuneratória, precatórios e CIDE sobre serviços digitais.
- CF e ADCT: o script agora acha sozinho o texto atualizado mais recente da Câmara. A CF vem do PDF e o ADCT do HTML, os dois atualizados até a EC 142. Por isso, a EC 143 está em arquivo próprio.

**Leis complementares**
- **LC 239/2026** (24/11/2026): permite compensar créditos de PIS/Cofins com débitos da CBS e limita o regime especial do art. 106 da LC 214.

**Regulamentos**
- **Decreto 13.194/2026** (02/12/2026): altera o Regulamento da CBS. O texto consolidado do Decreto 12.955 na Câmara foi atualizado em 03/12/2026 e já incorpora essas alterações.
- **Resolução CGIBS 23/2026** (02/12/2026): altera amplamente o Regulamento do IBS (Resolução CGIBS 6/2026, que segue no texto original).
- Resoluções CGIBS **21** (Comissão de Ética), **22** (orçamento) e **24** (licitações). Portaria CGIBS **14/2026** (SIGEF).

**Senado Federal** (pasta nova `13-senado-federal`)
- **Resolução do Senado 61/2026**: alíquota de referência da CBS para 2027 de **10,5%** e redutor de **39,7%** nas compras governamentais.

**Atos Conjuntos RFB/CGIBS**
- **AC 9** (PNCT 2027), **AC 10** (pagamento da CBS e do IBS nas remessas internacionais pelo RTS), **AC 11** (valor de mercado de imóveis para o redutor de ajuste, com a retificação), **AC 12** (regras de emissão dos 18 documentos fiscais eletrônicos) e **AC 13** (atualização dos valores dos regulamentos pelo IPCA).
- Atos Técnicos Conjuntos **13, 14 e 15/2026** (DF-e, NFS-e e DeRE).

**Ministério da Fazenda e Receita Federal**
- **Portaria MF 3.543/2026**: substitui o Anexo da Portaria MF 3.074/2026, que traz as alíquotas da CBS sobre combustíveis.
- **IN RFB 2.355/2026**: restituição, compensação e ressarcimento da CBS (altera a IN RFB 2.055/2021).

**Pendente de acompanhamento**
- **PL 6.155/2026** (ajuste fiscal): incorporou as alíquotas do Imposto Seletivo de 2027 da MP 1.399/2026 e foi enviado à sanção em 11/12/2026. Será incluído quando virar lei.
- Texto consolidado do ADCT e da CF com a EC 143: será trocado automaticamente quando a Câmara publicar.

**Ferramentas**
- Descoberta automática ampliada: agora inclui o Senado (dados abertos), com uma lista de atos ignorados (`scripts/ignorados.json`) e um relatório em `scripts/novidades.json`.
- Rotina diária em `scripts/rotina_diaria.sh`. Os textos só são regravados quando o conteúdo muda de fato.
- Correção: nos textos de "publicação original" da Câmara, o menu e o rodapé do site entravam junto com a norma. Também foi removido o recuo que impedia buscas como `^Art\. 1º`.
