"""Dados de referência extraídos do Parecer Técnico e do Dossiê Coach Tax.

Posição em 13/12/2026. Itens marcados "a confirmar" vêm dos próprios documentos
e ainda dependem de verificação no portal oficial.
"""

from __future__ import annotations

from datetime import date

POSICAO = date(2026, 12, 13)
GO_LIVE_CBS = date(2027, 1, 1)

EMPRESA = {
    "Razão social": "Häfele Brasil Ltda.",
    "Atividade": "Importação e revenda de ferragens/ferramentas para móveis; equiparada a industrial (IPI); CNAE 4672-9/00",
    "Regime": "Lucro Real (CRT 3); PIS/Cofins não cumulativos até 31/12/2026",
    "Localização": "Pinhais/PR; vendas para todo o país",
    "Benefício": "Paraná Competitivo (Decreto 7.721/2024)",
    "NCMs-chave": "8301, 8302, 8205, 8207, 7318, 3920",
    "Serviços": "Cursos e treinamentos (NFS-e)",
}

DESTAQUES = [
    "14/12/2026: entram em produção a NT 2025.002 v1.60, NT 2026.008, 2026.006, 2026.005, 2026.002 v1.11 e o Ajuste SINIEF 29/2026. Validar emissor/ERP.",
    "CBS 2027: Resolução do Senado 61/2026 fixou referência de 10,5% e alíquota padrão de 10,4%; IBS 0,1% (0,05% UF + 0,05% município).",
    "Devolução (finNFe=4): NT 2025.002 v1.53 em produção desde 16/11/2026. refNFe na raiz (uma nota) ou DFeReferenciado por item, nunca os dois.",
    "PIS/Cofins: IN RFB 2.355/2026 criou o PUC. Fechar saldo na EFD-Contribuições de dez/2026 e inventariar estoque em 31/12/2026.",
    "Paraná Competitivo × Fundo de Compensação: risco real de exclusão (benefício ligado a atividade comercial/importação).",
    "ADI 8053 pede adiar a cobrança da CBS; sem liminar até 13/12/2026. Cenário-base: go-live em 01/01/2027.",
]

# (data, marco, efeito)
LINHA_DO_TEMPO = [
    ("2019-04-03", "PEC 45/2019 apresentada na Câmara", "Origem do IBS/CBS (modelo do CCiF)."),
    ("2019-07-09", "PEC 110/2019 apresentada no Senado", "Texto paralelo, com Imposto Seletivo."),
    ("2023-07-07", "Câmara aprova a PEC 45", "Texto-base segue ao Senado."),
    ("2023-11-08", "Senado aprova com alterações (53 x 24)", "Retorno à Câmara."),
    ("2023-12-20", "EC 132/2023 promulgada", "Cria IBS, CBS e IS; extingue PIS, Cofins, IPI (exceto ZFM), ICMS e ISS na transição."),
    ("2025-01-16", "LC 214/2025 sancionada", "Regulamenta IBS, CBS e IS."),
    ("2025-11-26", "Instrução Siscomex 116/2025", "cClassTrib obrigatório por item em DI e Duimp a partir de 01/01/2026."),
    ("2025-12-22", "Ato Conjunto RFB/CGIBS 1/2025", "Tolerância de penalidades até 01/08/2026."),
    ("2026-01-13", "LC 227/2026", "Cria o CGIBS, processo administrativo e penalidades; altera 131 artigos da LC 214."),
    ("2026-04-29", "Decreto 12.955/2026", "Regulamento da CBS."),
    ("2026-04-30", "Resolução CGIBS 6/2026", "Regulamento do IBS."),
    ("2026-06-03", "Ato Conjunto 2/2026", "Manual do split payment."),
    ("2026-06-29", "Portaria SRE 34/2026 (SP)", "Exclui 174 itens do ICMS-ST de SP a partir de 01/10/2026."),
    ("2026-07-29", "Resolução CGIBS 14/2026", "Fluxo do IBS em 2027: fato gerador jan, pagamento fev, distribuição mar."),
    ("2026-07-30", "Ato Conjunto RFB/CGIBS 4/2026", "Cronograma por documento fiscal."),
    ("2026-08-01", "Fim da tolerância de penalidades", "Boa-fé deixa de afastar penalidades."),
    ("2026-08-03", "NF-e/NFC-e com IBS/CBS", "Obrigação legal dos campos IBS/CBS."),
    ("2026-09-27", "Nova Duimp em produção", "IBS/CBS por item; CST/cClassTrib definidos pelo sistema."),
    ("2026-10-01", "DIR em vigor; pacote de 5 NTs da NF-e", "Inclui novo layout do DANFE."),
    ("2026-11-04", "MP 1.399/2026", "Alíquotas do IS (não alcança ferragens)."),
    ("2026-11-13", "Ato Conjunto 7/2026 (DOU)", "Reprograma prazos de NFS-e, NFAg/NFGas, BP-e, NF-e ABI e DeRE."),
    ("2026-11-16", "Produção: NT 2025.002 v1.53 e NT 2026.007", "Nova regra de devolução."),
    ("2026-11-25", "ADI 8053 (CNA, CNC, CNT)", "Pede adiar a cobrança da CBS; relator Toffoli."),
    ("2026-12-02", "Decreto 13.194/2026; Res. CGIBS 23/2026; Ato Conjunto 9/2026", "Ajustes do regulamento; PNCT 2027."),
    ("2026-12-05", "Ato Técnico Conjunto 14/2026", "Aprova NT 2025.002 v1.60 e NT 2026.010 v1.10."),
    ("2026-12-11", "Resolução do Senado 61/2026; IN RFB 2.355/2026", "CBS 2027: referência 10,5%; cria o PUC."),
]

# (data, documento/evento, situação, observação)
CALENDARIO = [
    ("2026-08-03", "NF-e / NFC-e (regime regular)", "Confirmado", "Mantido pelo Ato 7/2026"),
    ("2026-08-03", "NFS-e Via", "Confirmado", ""),
    ("2026-10-01", "DIR (Declaração de Importação de Remessa)", "Confirmado", ""),
    ("2026-10-01", "NFS-e demais serviços gerais do ISS", "A confirmar", "Leituras conflitantes: 01/10/2026 ou 01/01/2027"),
    ("2026-12-01", "NF-e de sujeito passivo não contribuinte de ICMS", "Confirmado", ""),
    ("2026-12-14", "Produção: NT 2025.002 v1.60, NT 2026.008/006/005, 2026.002 v1.11, Ajuste SINIEF 29", "Confirmado", "Validar emissor/ERP"),
    ("2026-12-15", "DeRE: 1ª entrega mensal", "Confirmado", "Antes 15/11"),
    ("2026-12-31", "Fim do regime PIS/Cofins; inventário de estoque; correção PNCT 2026", "Confirmado", ""),
    ("2027-01-01", "CBS em vigor (10,4%); IBS 0,1%; IPI zerado (exceto ZFM)", "Confirmado", "Sujeito à ADI 8053"),
    ("2027-01-01", "Duimp e NF-e de importação de bens materiais", "Confirmado", "Ato 4/2026, art. 1º §3º"),
    ("2027-01-01", "NF-e com tributação monofásica", "Confirmado", ""),
    ("2027-01-01", "NFS-e bens imateriais, condomínio e locações", "Confirmado", ""),
    ("2027-01-01", "NFAg / NFGas", "Confirmado", "Antes 01/12/2026"),
    ("2027-01-31", "Novo DANFE (NT 2026.010 v1.10)", "A confirmar", "Produção \"até 01/2027\", sem dia fixado"),
    ("2027-01-11", "NT 2026.011: homologação dos eventos (1ª fase)", "Confirmado", ""),
    ("2027-01-18", "NT 2026.011: produção dos eventos (1ª fase)", "Confirmado", ""),
    ("2027-02-15", "D-1121 / D-2102", "Confirmado", ""),
    ("2027-02-28", "1º ciclo do IBS: pagamento (fato gerador em janeiro)", "Confirmado", "Res. CGIBS 14/2026"),
    ("2027-03-01", "Simples Nacional (NF-e e NFC-e)", "Confirmado", ""),
    ("2027-03-01", "NFS-e plataformas digitais e subitens 1.03, 1.05, 1.09, 16.01", "Confirmado", ""),
    ("2027-03-01", "BP-e e NF-e ABI", "Confirmado", ""),
    ("2027-03-01", "NT 2026.008: produção da regra NB01-30; rejeição 1281", "Confirmado", ""),
    ("2027-03-22", "NT 2025.002 v1.60: novas regras (1ª data)", "Confirmado", ""),
    ("2027-04-05", "NT 2026.011: produção dos eventos (2ª fase)", "Confirmado", ""),
    ("2027-04-26", "NT 2025.002 v1.60: novas regras (2ª data)", "Confirmado", ""),
    ("2027-06-30", "Limite de apropriação do crédito presumido de estoque", "Confirmado", "Decreto 12.955, arts. 605–613"),
    ("2028-01-01", "Split payment obrigatório (provável)", "A confirmar", "Sem ato formal"),
    ("2028-12-31", "Prazo para habilitação ao Fundo de Compensação", "Confirmado", "Portaria RFB 635/2025"),
    ("2029-01-01", "Início da transição ICMS/ISS → IBS (90%)", "Confirmado", "ADCT art. 128"),
    ("2033-01-01", "ICMS e ISS extintos; fim de DIFAL, ICMS-ST e GNRE", "Confirmado", ""),
    ("2033-02-01", "Saldo credor de ICMS compensa IBS em 240 parcelas", "Confirmado", "LC 227, art. 32 ss."),
]

# (status, prazo, ação, área, concluída)
PLANO_ACAO = [
    ("EM VIGOR", "01/10/2026", "DIR em vigor para bens importados. Confirmar a operação real com o despachante.", "Comércio Exterior"),
    ("VERIFICAR", "30/09/2026", "Checar se o inventário de 30/09 (ressarcimento de ICMS-ST, se NCM 8301/8302 estiverem na Portaria SRE 34/2026-SP) foi executado.", "Fiscal / Logística"),
    ("AMANHÃ", "14/12/2026", "NT 2025.002 v1.60 e demais NTs em produção: validar emissor/ERP, rejeição 1289 e notas de débito 03, 08 e 09.", "TI Fiscal"),
    ("URGENTE", "15/12/2026", "Verificar a entrega da DeRE.", "Fiscal"),
    ("URGENTE", "31/12/2026", "Corrigir inconsistências comunicadas no PNCT 2026.", "Fiscal"),
    ("URGENTE", "31/12/2026", "Levantar saldos de PIS/Cofins (arts. 378 ss. LC 214) para compensar com CBS ou outros tributos federais.", "Fiscal / Contábil"),
    ("URGENTE", "31/12/2026", "Inventário de estoque por item/NCM com custo e PIS/Cofins-Importação pagos; memória de cálculo.", "Fiscal / Logística"),
    ("URGENTE", "Antes de 01/01/2027", "Emitir NFS-e dos cursos com IBS/CBS em alíquota cheia (leitura mais conservadora do Ato 4/7).", "TI Fiscal / Comercial"),
    ("URGENTE", "Antes de 01/01/2027", "Conferir com o despachante a nova Duimp: fundamento legal, local de consumo por item e CST/cClassTrib derivados na API; reconciliar com a NF-e de entrada.", "Comércio Exterior / Fiscal"),
    ("URGENTE", "Antes de 01/01/2027", "Montar e versionar a matriz NCM × CST × cClassTrib por tipo de operação e testar em homologação (rejeições 1023 e 1024).", "Fiscal / TI"),
    ("URGENTE", "01/01/2027", "Go-live da CBS: reprecificar com CBS 10,4% + IBS 0,1%; extinção de PIS/Cofins; importação com NF-e conforme a Duimp.", "Fiscal / Comercial"),
    ("URGENTE", "Até 01/2027", "Adequar o DANFE à NT 2026.010 v1.10 (confirmar o dia no portal).", "TI Fiscal"),
    ("NOVO", "Jan/2027", "Fechar EFD-Contribuições de dez/2026 e planejar o PUC por trimestre.", "Fiscal"),
    ("NOVO", "11/01 e 18/01/2027", "Testar e colocar em produção os eventos da NT 2026.011.", "TI Fiscal"),
    ("NOVO", "Fev/2027", "Primeiro ciclo do IBS: fato gerador em janeiro, pagamento em fevereiro (Res. CGIBS 14/2026).", "Fiscal / Tesouraria"),
    ("NOVO", "01/03/2027", "Marcos: regra NB01-30 (NT 2026.008), Simples Nacional, plataformas digitais e subitens de NFS-e.", "TI Fiscal"),
    ("NOVO", "Jan–Mar/2027", "Parecer jurídico sobre Paraná Competitivo × Fundo de Compensação.", "Jurídico"),
    ("NOVO", "22/03 e 26/04/2027", "Novas regras da NT 2025.002 v1.60.", "TI Fiscal"),
    ("NOVO", "30/06/2027", "Apropriar crédito presumido de estoque, se houver.", "Fiscal"),
    ("NOVO", "Até 31/12/2028", "Avaliar se os benefícios do Paraná Competitivo são onerosos e se habilitam ao Fundo; protocolar o pedido.", "Fiscal / Jurídico"),
    ("NOVO", "2028", "Preparar o split payment (integração bancária, NT 2026.006 e fluxo de caixa).", "Tesouraria / TI"),
    ("Contínuo", "Contínuo", "Buscar certificação OEA para diferir o pagamento de IBS/CBS na importação.", "Diretoria / Compliance"),
    ("Contínuo", "Contínuo", "Auditar a tabela de cClassTrib a cada versão da NT 2025.002.", "Fiscal / TI"),
    ("Contínuo", "Contínuo", "Acompanhar a ADI 8053: plano A (go-live 01/01/2027) e plano B (manter o ciclo PIS/Cofins).", "Diretoria / Jurídico"),
]

# Matriz inicial NCM × operação × CST × cClassTrib (premissa dos documentos)
MATRIZ_NCM = [
    ("8301.xx.xx", "Fechaduras, cadeados e partes", "Revenda interna", "000", "000001", "Tributação integral (H)"),
    ("8301.60.00", "Partes de fechaduras", "Revenda interna", "000", "000001", "Tributação integral (H)"),
    ("8302.10.00", "Dobradiças", "Revenda interna", "000", "000001", "ST por UF a conferir (H)"),
    ("8302.20.00", "Rodízios", "Revenda interna", "000", "000001", "ST por UF a conferir (H)"),
    ("8302.42.00", "Guarnições e ferragens para móveis", "Revenda interna", "000", "000001", "ST por UF a conferir (H)"),
    ("8302.50.00", "Porta-chapéus, cabides e suportes", "Revenda interna", "000", "000001", "Tributação integral (H)"),
    ("8205.xx.xx", "Ferramentas manuais", "Revenda interna", "000", "000001", "SP alterou o ICMS-ST (Portaria SRE 34/2026)"),
    ("8207.xx.xx", "Ferramentas intercambiáveis", "Revenda interna", "000", "000001", "SP alterou o ICMS-ST (Portaria SRE 34/2026)"),
    ("7318.12.00", "Parafusos", "Revenda interna", "000", "000001", "Tributação integral (H)"),
    ("7317.00.90", "Pregos e similares", "Revenda interna", "000", "000001", "Tributação integral (H)"),
    ("3920.49.00", "Placas/folhas plásticas", "Revenda interna", "000", "000001", "Tributação integral (H)"),
    ("3926.30.00", "Guarnições plásticas para móveis", "Revenda interna", "000", "000001", "Tributação integral (H)"),
    ("8302.42.00", "Guarnições e ferragens para móveis", "Importação (Duimp)", "000", "000001", "Definido pelo sistema a partir do fundamento legal"),
    ("8302.42.00", "Guarnições e ferragens para móveis", "Desconto incondicional", "410", "410036", "Código criado na v1.60 das tabelas"),
    ("8302.42.00", "Guarnições e ferragens para móveis", "Devolução", "000", "000001", "Repete a classificação da nota original"),
]

OPERACOES = [
    "Revenda interna", "Revenda interestadual", "Importação (Duimp)",
    "Devolução", "Bonificação", "Desconto incondicional", "Zona Franca",
]

PONTOS_A_CONFIRMAR = [
    "Data de início da NFS-e para os demais serviços gerais do ISS (01/10/2026 ou 01/01/2027).",
    "Dia de produção da NT 2026.010 v1.10 (\"até 01/2027\").",
    "Se os CESTs das NCMs 8301/8302 constam dos anexos revogados pela Portaria SRE 34/2026-SP.",
    "Enquadramento do Paraná Competitivo como benefício oneroso para o Fundo; existência de declaração de aptidão.",
    "Data formal de obrigatoriedade do split payment.",
    "Se 8301/8302 têm cClassTrib específico além do 000001 e qual a versão vigente da tabela.",
    "Como a Duimp exibe CST/cClassTrib derivados (hoje só na API) e código sugerido pelo Portal Único.",
    "Desfecho da ADI 8053 e data de início do Imposto Seletivo.",
    "Nomes exatos das tags XML do DFeReferenciado (conferir no XSD oficial).",
    "Conteúdo da LC 235/2026; Portaria RFB 727/2026; NPF Conjunta REPR/CAET 002/2026.",
    "Leitura de que a base do ICMS inclui IBS/CBS de 2027 a 2032 (Boletim SEFA-PR 028/2026).",
    "Dados internos da Häfele (saldos credores, benefícios efetivos, volumes) não verificados.",
]
