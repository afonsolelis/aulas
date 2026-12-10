# Gera a planilha de dados do caso do conselho da Rede Aurora, usada no TBL do
# Módulo III da turma Iguatemi (10/12/2026).
#
# Uso: python scripts/kit-iguatemi/gera-planilha-conselho.py
# Saída: pages/palestras/assets/iguatemi/kit/rede-aurora-dados-conselho.xlsx
#
# A Rede Aurora é fictícia e todos os números são sintéticos. Os totais batem
# com o relatório anual de 2025 e com a proposta do Aurora Cerrado, que estão
# em scripts/kit-iguatemi/fontes/. A geração é determinística (semente fixa).
import random
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / 'pages/palestras/assets/iguatemi/kit/rede-aurora-dados-conselho.xlsx'
random.seed(20261210)

MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez']
# Peso de cada mês nas vendas do ano: dezembro concentra o Natal, e maio e novembro têm datas comerciais.
SAZONAL = [0.072, 0.066, 0.076, 0.078, 0.088, 0.080, 0.079, 0.080, 0.076, 0.082, 0.094, 0.129]

# nome, cidade, região, ABL (mil m²), participação, ocupação 2025, vendas por m² em 2025 (R$ mil),
# crescimento das vendas em 2025, custo de ocupação 2025, inadimplência 2024 e 2025,
# inclinação dentro de 2025 (variação do segundo semestre em relação à tendência do ano)
SHOPPINGS = [
    ('Aurora Parque',   'Capital do Sudeste A',      'Sudeste',      92, 0.78, 0.974, 36.0,  0.110, 0.102, 0.017, 0.016,  0.00),
    ('Aurora Lagoa',    'Capital do Sudeste A',      'Sudeste',      64, 1.00, 0.981, 30.0,  0.012, 0.149, 0.029, 0.048, -0.09),
    ('Aurora Serra',    'Capital do Sul A',          'Sul',          58, 0.62, 0.952, 29.0,  0.090, 0.115, 0.023, 0.022,  0.00),
    ('Aurora Mar',      'Capital do Nordeste A',     'Nordeste',     71, 0.51, 0.948, 25.0,  0.085, 0.119, 0.029, 0.028,  0.00),
    ('Aurora Norte',    'Capital do Norte',          'Norte',        62, 0.55, 0.910, 19.0, -0.030, 0.142, 0.041, 0.056, -0.03),
    ('Aurora Vale',     'Capital do Sudeste B',      'Sudeste',      55, 1.00, 0.923, 20.0, -0.010, 0.138, 0.039, 0.051, -0.02),
    ('Aurora Porto',    'Capital do Sul B',          'Sul',          48, 0.70, 0.905, 21.0, -0.040, 0.146, 0.043, 0.060, -0.03),
    ('Aurora Jardins',  'Capital do Sudeste A',      'Sudeste',      44, 1.00, 0.986, 38.0,  0.120, 0.094, 0.013, 0.012,  0.00),
    ('Aurora Sol',      'Capital do Nordeste B',     'Nordeste',     52, 0.60, 0.968, 26.0,  0.090, 0.112, 0.025, 0.024,  0.00),
    ('Aurora Bosque',   'Capital do Sul A',          'Sul',          41, 0.85, 0.975, 28.0,  0.100, 0.108, 0.021, 0.020,  0.00),
    ('Aurora Central',  'Capital do Sudeste C',      'Sudeste',      57, 0.38, 0.970, 27.0,  0.100, 0.116, 0.026, 0.025,  0.00),
    ('Aurora Ilha',     'Capital do Sudeste C',      'Sudeste',      39, 1.00, 0.982, 31.0,  0.130, 0.098, 0.016, 0.015,  0.00),
    ('Aurora Planalto', 'Capital do Sudeste B',      'Sudeste',      51, 0.45, 0.969, 24.0,  0.090, 0.120, 0.030, 0.029,  0.00),
    ('Aurora Dunas',    'Capital do Nordeste A',     'Nordeste',     46, 0.72, 0.972, 23.0,  0.100, 0.123, 0.031, 0.030,  0.00),
]
TOTAL_VENDAS = {2024: 19800.0, 2025: 21400.0}   # R$ milhões, relatório anual
TOTAL_NOI_2025 = 1350.0                          # R$ milhões, relatório anual
FRAGEIS = {'Aurora Norte', 'Aurora Vale', 'Aurora Porto'}

# Participação de cada segmento nas vendas e variação de 2024 para 2025, nos shoppings
# saudáveis e nos três em que a moda perde venda para o comércio eletrônico.
SEGMENTOS = [
    # nome, peso, variação saudável, variação frágil, inadimplência saudável, inadimplência frágil
    ('Moda e acessórios',     0.34, 0.06, -0.15, 0.028, 0.104),
    ('Alimentação',           0.17, 0.12,  0.10, 0.016, 0.021),
    ('Serviços e lazer',      0.11, 0.15,  0.13, 0.012, 0.018),
    ('Casa e eletrônicos',    0.14, 0.08,  0.02, 0.022, 0.039),
    ('Âncoras e megalojas',   0.24, 0.09,  0.03, 0.006, 0.009),
]


def arred(v, casas=1):
    return round(v + 1e-9, casas)


def montar():
    # Vendas anuais por shopping, escaladas para os totais do relatório.
    bruto25 = {s[0]: s[3] * s[6] for s in SHOPPINGS}
    bruto24 = {s[0]: bruto25[s[0]] / (1 + s[7]) for s in SHOPPINGS}
    f25 = TOTAL_VENDAS[2025] / sum(bruto25.values())
    f24 = TOTAL_VENDAS[2024] / sum(bruto24.values())
    vendas = {s[0]: {2024: bruto24[s[0]] * f24, 2025: bruto25[s[0]] * f25} for s in SHOPPINGS}

    # Série mensal: sazonalidade comum, inclinação do segundo semestre de 2025 e ruído pequeno.
    mensal = []
    for s in SHOPPINGS:
        nome, incl = s[0], s[11]
        for ano in (2024, 2025):
            pesos = []
            for m in range(12):
                p = SAZONAL[m] * (1 + random.uniform(-0.02, 0.02))
                if ano == 2025 and incl:
                    p *= 1 + incl * (m - 5.5) / 5.5
                pesos.append(p)
            soma = sum(pesos)
            for m in range(12):
                v = vendas[nome][ano] * pesos[m] / soma
                ocup = s[5] + (0.004 if ano == 2024 and nome in FRAGEIS else 0) + random.uniform(-0.003, 0.003)
                if nome in FRAGEIS:
                    ocup = s[5] + (0.030 - 0.0025 * (m + (12 if ano == 2025 else 0))) + 0.0275
                inad_a, inad_b = s[9], s[10]
                inad = (inad_a if ano == 2024 else inad_a + (inad_b - inad_a) * (m + 1) / 12 * 1.6)
                fluxo = v / (0.118 + (0.03 if s[6] > 30 else 0))   # mil visitas: tíquete maior nos shoppings de maior venda
                mensal.append([nome, ano, MESES[m], arred(v, 2), arred(fluxo, 0), arred(ocup * 100, 1), arred(inad * 100, 1)])

    # Segmentos por shopping.
    seg = []
    for s in SHOPPINGS:
        nome = s[0]
        fragil = nome in FRAGEIS
        base25 = {g[0]: g[1] * (1 + (g[3] if fragil else g[2])) for g in SEGMENTOS}
        k = vendas[nome][2025] / sum(base25.values())
        base24 = {g[0]: g[1] for g in SEGMENTOS}
        k24 = vendas[nome][2024] / sum(base24.values())
        for g in SEGMENTOS:
            ruido = random.uniform(-0.004, 0.004)
            seg.append([nome, g[0], arred(base24[g[0]] * k24, 1), arred(base25[g[0]] * k, 1),
                        arred(((g[5] if fragil else g[4]) + ruido / 2) * 100, 1)])
    return vendas, mensal, seg


def planilha():
    vendas, mensal, seg = montar()
    wb = Workbook()

    def aba(titulo, cabecalho, linhas, larguras):
        ws = wb.create_sheet(titulo)
        ws.append(cabecalho)
        for c in ws[1]:
            c.font = Font(bold=True, color='FFFFFF')
            c.fill = PatternFill('solid', fgColor='2E2640')
            c.alignment = Alignment(wrap_text=True, vertical='center')
        for l in linhas:
            ws.append(l)
        for i, w in enumerate(larguras, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = 'A2'
        return ws

    # --- Leia-me
    ws = wb.active
    ws.title = 'Leia-me'
    textos = [
        'Rede Aurora · Dados para o conselho · 2024 e 2025',
        'Documento fictício criado para a oficina AI for Business do Inteli Exec. A Rede Aurora não existe, e todos os números são sintéticos.',
        '',
        'Abas',
        'Shoppings: uma linha por shopping, com área, ocupação, vendas dos lojistas, NOI, custo de ocupação e inadimplência.',
        'Mensal: vendas, fluxo de visitantes, ocupação e inadimplência de cada shopping em cada mês de 2024 e 2025.',
        'Segmentos: vendas de 2024 e 2025 e inadimplência de 2025 por segmento de loja, em cada shopping.',
        'Contratos: parcela da área com contrato a vencer em 2027, 2028 e 2029, aluguel médio e parcela dos lojistas que informam vendas.',
        'Investimentos: os projetos que disputam o capex de 2027 a 2029, com as premissas de cada um.',
        '',
        'Definições',
        'ABL: área bruta locável, em mil m².',
        'Vendas dos lojistas: informadas pelos próprios lojistas, em R$ milhões. Em 2025, 23% dos lojistas não enviaram todos os meses.',
        'NOI: resultado operacional líquido do shopping, em R$ milhões, considerando 100% do ativo.',
        'Custo de ocupação: aluguel, condomínio e fundo de promoção como percentual das vendas do lojista. Acima de 14% costuma indicar lojista pressionado.',
        'Inadimplência: percentual do aluguel faturado e não recebido no período.',
    ]
    for t in textos:
        ws.append([t])
    ws['A1'].font = Font(bold=True, size=14)
    ws['A4'].font = ws['A11'].font = Font(bold=True)
    ws.column_dimensions['A'].width = 140

    # --- Shoppings
    bruto_noi = {s[0]: vendas[s[0]][2025] * s[8] * (0.60 if s[0] in FRAGEIS else 0.535) for s in SHOPPINGS}
    k_noi = TOTAL_NOI_2025 / sum(bruto_noi.values())
    linhas = []
    for s in SHOPPINGS:
        nome = s[0]
        v24, v25 = vendas[nome][2024], vendas[nome][2025]
        ocup24 = s[5] + (0.034 if nome in FRAGEIS else 0.001)
        linhas.append([nome, s[1], s[2], s[3], arred(s[4] * 100, 0), arred(ocup24 * 100, 1), arred(s[5] * 100, 1),
                       arred(v24, 1), arred(v25, 1), arred((v25 / v24 - 1) * 100, 1),
                       arred(v25 / s[3], 1), arred(bruto_noi[nome] * k_noi, 1),
                       arred(s[8] * 100, 1), arred(s[9] * 100, 1), arred(s[10] * 100, 1)])
    aba('Shoppings',
        ['Shopping', 'Cidade', 'Região', 'ABL (mil m²)', 'Participação da rede (%)', 'Ocupação 2024 (%)', 'Ocupação 2025 (%)',
         'Vendas 2024 (R$ mi)', 'Vendas 2025 (R$ mi)', 'Variação das vendas (%)', 'Vendas por m² 2025 (R$ mil)',
         'NOI 2025 (R$ mi)', 'Custo de ocupação 2025 (%)', 'Inadimplência 2024 (%)', 'Inadimplência 2025 (%)'],
        linhas, [18, 24, 11, 10, 13, 12, 12, 13, 13, 12, 14, 12, 14, 14, 14])

    aba('Mensal', ['Shopping', 'Ano', 'Mês', 'Vendas (R$ mi)', 'Fluxo (mil visitas)', 'Ocupação (%)', 'Inadimplência (%)'],
        mensal, [18, 8, 8, 14, 16, 12, 16])

    aba('Segmentos', ['Shopping', 'Segmento', 'Vendas 2024 (R$ mi)', 'Vendas 2025 (R$ mi)', 'Inadimplência 2025 (%)'],
        seg, [18, 24, 18, 18, 20])

    # --- Contratos: parcela da ABL a vencer e aluguel médio.
    contratos = []
    venc = {'Aurora Parque': (14, 12, 9), 'Aurora Lagoa': (16, 11, 8), 'Aurora Serra': (9, 10, 8), 'Aurora Mar': (8, 9, 10),
            'Aurora Norte': (15, 13, 9), 'Aurora Vale': (13, 12, 8), 'Aurora Porto': (16, 12, 10), 'Aurora Jardins': (9, 10, 9),
            'Aurora Sol': (8, 9, 9), 'Aurora Bosque': (9, 9, 8), 'Aurora Central': (8, 10, 9), 'Aurora Ilha': (10, 9, 8),
            'Aurora Planalto': (9, 8, 9), 'Aurora Dunas': (8, 9, 8)}
    informam = {'Aurora Norte': 64, 'Aurora Vale': 68, 'Aurora Porto': 61, 'Aurora Lagoa': 79}
    for s in SHOPPINGS:
        nome = s[0]
        v25 = vendas[nome][2025]
        aluguel_m2_mes = v25 * 1000 * s[8] * 0.62 / (s[3] * s[5]) / 12   # R$ por m² por mês
        a, b, c = venc[nome]
        contratos.append([nome, a, b, c, a + b + c, arred(aluguel_m2_mes, 0), arred(s[8] * 100, 1),
                          informam.get(nome, random.choice([80, 81, 82, 83, 84, 85]))])
    aba('Contratos',
        ['Shopping', 'ABL a vencer em 2027 (%)', 'ABL a vencer em 2028 (%)', 'ABL a vencer em 2029 (%)', 'ABL a vencer de 2027 a 2029 (%)',
         'Aluguel médio (R$ por m² por mês)', 'Custo de ocupação 2025 (%)', 'Lojistas que informam vendas todos os meses (%)'],
        contratos, [18, 14, 14, 14, 16, 16, 14, 20])

    # --- Investimentos
    inv = [
        ['Aurora Cerrado (novo shopping)', 'Capital do Centro-Oeste', 620, 315, 62, 13.2, 89, 36, 'Abertura em 2030',
         'Vendas e aluguel por m² iguais aos do Aurora Serra; 38% da ABL com carta de intenção e nenhum contrato assinado; sem estudo de potencial da região.'],
        ['Ampliação do Aurora Parque', 'Capital do Sudeste A', 310, 310, 28, 14.5, 71, 30, 'Entrega em 2029',
         'Aluguel por m² da área nova igual ao atual do Aurora Parque; lista de espera de lojistas informada pela diretoria comercial.'],
        ['Ampliação do Aurora Lagoa', 'Capital do Sudeste A', 190, 190, 19, 16.2, 64, 24, 'Entrega em 2029',
         'Aluguel por m² da área nova 12% acima do atual do Aurora Lagoa; ocupação de 98% mantida.'],
        ['Requalificação de Norte, Vale e Porto', 'Três capitais', 180, 180, 0, 12.0, 14, 18, 'Entrega em 2028',
         'Troca de 22 mil m² de moda por alimentação, serviços e lazer; ocupação de volta a 95% em dois anos.'],
    ]
    aba('Investimentos',
        ['Projeto', 'Local', 'Capex total (R$ mi)', 'Capex dentro do limite de 18 meses (R$ mi)', 'ABL adicional (mil m²)',
         'TIR real projetada (%)', 'VPL (R$ mi)', 'Prazo de obra (meses)', 'Marco', 'Premissas declaradas pela diretoria'],
        inv, [36, 22, 12, 18, 12, 12, 10, 12, 18, 110])
    for r in wb['Investimentos'].iter_rows(min_row=2):
        r[9].alignment = Alignment(wrap_text=True, vertical='top')

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    wb.save(SAIDA)
    return vendas, mensal, seg, linhas, contratos


def conferir(vendas, mensal, seg, linhas, contratos):
    """Imprime os fatos que o caso e o TBL citam, para conferência contra a planilha."""
    print('ABL total', sum(l[3] for l in linhas), '| vendas', arred(sum(l[7] for l in linhas), 0), arred(sum(l[8] for l in linhas), 0),
          '| NOI', arred(sum(l[11] for l in linhas), 0))
    ocup = sum(l[3] * l[6] for l in linhas) / sum(l[3] for l in linhas)
    print('ocupação média ponderada 2025', arred(ocup, 1))
    for l in linhas:
        print(f'{l[0]:16} ABL {l[3]:3} ocup {l[5]:5}->{l[6]:5} vendas {l[7]:7}->{l[8]:7} ({l[9]:+5}%) v/m2 {l[10]:5} NOI {l[11]:6} custo {l[12]:5} inad {l[13]}->{l[14]}')
    # Quarto trimestre de 2025 contra o de 2024.
    for nome in ('Aurora Lagoa', 'Aurora Parque', 'Aurora Norte', 'Aurora Vale', 'Aurora Porto'):
        q = {a: sum(m[3] for m in mensal if m[0] == nome and m[1] == a and m[2] in ('out', 'nov', 'dez')) for a in (2024, 2025)}
        h1 = {a: sum(m[3] for m in mensal if m[0] == nome and m[1] == a and m[2] in MESES[:6]) for a in (2024, 2025)}
        print(nome, 'T4', arred((q[2025] / q[2024] - 1) * 100, 1), '% | 1º semestre', arred((h1[2025] / h1[2024] - 1) * 100, 1), '%')
    fr = [x for x in seg if x[0] in FRAGEIS]
    for g in SEGMENTOS:
        a = sum(x[2] for x in fr if x[1] == g[0]); b = sum(x[3] for x in fr if x[1] == g[0])
        oa = sum(x[2] for x in seg if x[0] not in FRAGEIS and x[1] == g[0]); ob = sum(x[3] for x in seg if x[0] not in FRAGEIS and x[1] == g[0])
        print(f'{g[0]:22} frágeis {arred(a,0)}->{arred(b,0)} ({arred((b/a-1)*100,1):+}%) | demais ({arred((ob/oa-1)*100,1):+}%)')
    tot = {a: sum(vendas[n][a] for n in FRAGEIS) for a in (2024, 2025)}
    print('três frágeis: vendas', arred(tot[2024], 0), arred(tot[2025], 0), arred((tot[2025] / tot[2024] - 1) * 100, 1), '% | NOI',
          arred(sum(l[11] for l in linhas if l[0] in FRAGEIS), 0), '| ABL', sum(l[3] for l in linhas if l[0] in FRAGEIS))
    abl = sum(l[3] for l in linhas)
    venc = sum(c[4] * l[3] for c, l in zip(contratos, linhas)) / abl
    print('ABL a vencer 2027-29 (média ponderada)', arred(venc, 1), '%')
    alto = [l for l in linhas if l[12] >= 13.5]; baixo = [l for l in linhas if l[12] <= 10.5]
    def v(grupo):
        return arred(sum(c[4] * l[3] for c, l in zip(contratos, linhas) if l in grupo) / 100, 1)
    print('custo >= 13,5%:', [l[0] for l in alto], 'ABL a vencer (mil m²)', v(alto))
    print('custo <= 10,5%:', [l[0] for l in baixo], 'ABL a vencer (mil m²)', v(baixo))
    for c in contratos:
        print(c)


if __name__ == '__main__':
    dados = planilha()
    if '--fatos' in sys.argv:
        conferir(*dados)
    print('ok', SAIDA)
