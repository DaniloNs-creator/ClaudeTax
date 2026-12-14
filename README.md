# ClaudeTax

App Streamlit de apoio à **Reforma Tributária do Consumo** (IBS / CBS / IS): EC 132/2023, LC 214/2025,
LC 227/2026, Decreto 12.955/2026 (regulamento da CBS) e Resolução CGIBS 6/2026 (regulamento do IBS).

Os dados de referência vêm do Parecer Técnico à Diretoria e do Dossiê Coach Tax, ambos com posição em
13/12/2026, para uma importadora equiparada a industrial no Lucro Real (NCMs 8301/8302) com linha de cursos.

## Páginas

| Grupo | Página | O que faz |
|---|---|---|
| Visão geral | Painel | Alíquotas 2027, contagem até o go-live, destaques, correções sobre o parecer, próximas obrigações, ADI 8053 |
| | Linha do tempo | Marcos da PEC 45/2019 à Res. Senado 61/2026 |
| | Mapa normativo | Leis, decretos, resoluções, atos e INs, com busca e status de verificação |
| Importação e caixa | Duimp item a item | IBS/CBS por adição, IBS por UF/município de consumo, rateio de Siscomex/AFRMM, ICMS-Importação, OEA, comparação 2026, memória CSV |
| | Importação 2026 × 2027 | Visão rápida de um item |
| | Fluxo de caixa 2027 | Apuração mensal, saldo credor e efeito do split payment |
| Preço | Preço por UF | 27 UFs: 4% de importados, DIFAL a não contribuinte, IBS no destino, comparação com 2026 |
| | Preço de um item | Formação de preço e simulação em lote |
| | Transição 2026–2033 | Trajetória CBS/IBS × ICMS/ISS |
| Créditos da transição | Crédito de estoque | Hipóteses do art. 605, cálculo por item (9,25% ou PIS/Cofins-Importação pagos), 12 parcelas |
| | PIS/Cofins → PUC | Pedidos por trimestre e tributo, prazos de 5 anos, consumo contra CBS |
| Documentos fiscais | NF-e IBS/CBS | Cálculo do grupo IBSCBS com redução e diferimento, esboço do XML, regra de devolução v1.53, notas de débito, rejeições, NTs |
| | Matriz NCM × cClassTrib | Editor com validação (rejeições 1023/1024) e CSV |
| | Cursos (NFS-e) | Preço com ISS + IBS/CBS, B2B × B2C, crédito de insumos, datas da NFS-e |
| Gestão | Paraná Competitivo × Fundo | Teste de enquadramento, requisitos da Portaria 635/2025, redução do benefício até 2033 |
| | Calendário, Plano de ação, Pontos a confirmar | Prazos, checklist e diligências |

## Como rodar

```bash
pip install -r requirements.txt
streamlit run app.py
```

Testes:

```bash
pip install pytest
pytest -q
```

## Premissas importantes

- CBS padrão 2027 de 10,4% (referência 10,5% menos 0,1 p.p.) e IBS 0,1% (0,05% UF + 0,05% município).
- IBS/CBS na base do ICMS a partir de 2027, conforme o Boletim SEFA-PR 28/2026 (há controvérsia judicial; pode ser desligado nos simuladores).
- A alíquota de referência do IBS pleno (padrão 18,7%) é premissa citada no dossiê; a definitiva não foi fixada.
- Cálculos simplificados: ICMS-ST, base dupla do DIFAL, Paraná Competitivo no preço, drawback e câmbio não são modelados.
- Res. CGIBS 14/2026 trata do financiamento do CGIBS (não do calendário de recolhimento); DeRE não se aplica à Häfele.

> Apoio técnico. Não substitui parecer jurídico ou contábil.
