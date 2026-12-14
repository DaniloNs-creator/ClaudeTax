# ClaudeTax

App Streamlit de apoio à **Reforma Tributária do Consumo** (IBS / CBS / IS): EC 132/2023, LC 214/2025,
LC 227/2026, Decreto 12.955/2026 (regulamento da CBS) e Resolução CGIBS 6/2026 (regulamento do IBS).

Os dados de referência vêm do Parecer Técnico à Diretoria e do Dossiê Coach Tax, ambos com posição em
13/12/2026, para uma importadora equiparada a industrial no Lucro Real (NCMs 8301/8302) com linha de cursos.

## Páginas

| Grupo | Página | O que faz |
|---|---|---|
| Visão geral | Painel | Alíquotas 2027, contagem até o go-live da CBS, destaques, próximas obrigações, ADI 8053 |
| | Linha do tempo | Marcos da PEC 45/2019 à Res. Senado 61/2026, com filtro e busca |
| Simuladores | Importação 2026 × 2027 | Tributos no desembaraço (PIS/Cofins-Importação × CBS/IBS), ICMS por dentro, custo financeiro do crédito, opção OEA |
| | Preço de venda | Preço para manter a receita líquida com CBS/IBS "por fora"; simulação em lote com download CSV |
| | Transição 2026–2033 | Trajetória CBS/IBS × ICMS/ISS para mercadorias e cursos |
| Operação | Matriz NCM × cClassTrib | Editor por NCM e operação, importação/exportação CSV, validação de formato (rejeições 1023/1024) |
| | Calendário de obrigações | Ato Conjunto 4/2026 alterado pelo Ato 7/2026 e NTs da NF-e |
| | Plano de ação | Checklist com responsáveis e notas, exportável |
| | Pontos a confirmar | Lista de diligência do que os documentos não confirmaram |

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
- A inclusão de IBS/CBS na base do ICMS (2027–2032) é uma opção nos simuladores, porque a leitura ainda precisa ser confirmada.
- A alíquota de referência do IBS pleno (padrão 18,7%) é premissa citada no dossiê; a definitiva não foi fixada.
- Cálculos simplificados: não consideram ICMS-ST, DIFAL, FCP, Paraná Competitivo, drawback nem câmbio.

> Apoio técnico. Não substitui parecer jurídico ou contábil.
