"""Tradutor nosso: cada grupo de gasto da POF para os produtos da Tabela de Recursos e Usos.

O IBGE não publica esta ligação. A chave é o grupo mais fino do tradutor da POF ("Tradutor da
Despesa Geral", níveis 3 a 5, e, na alimentação, o nível 2 do "Tradutor da Alimentação", com
"A" na frente); o valor são os produtos do nível 68 da TRU (código de 5 dígitos). Feito em
09/12/2026 lendo o nome de cada grupo e de cada produto. A alíquota do grupo é a média das
alíquotas dos produtos, pesada pelo consumo das famílias em cada um (na TRU).

Os mesmos grupos valem para a POF 2017-2018 e a 2024-2025: o IBGE manteve os códigos.
"""

from __future__ import annotations

GRUPOS: dict[str, tuple[str, tuple[str, ...]]] = {
    # Alimentação no domicílio
    "A101": ("Cereais e feijão", ("10934", "01916")),
    "A102": ("Farinhas e massas", ("10935",)),
    "A103": ("Tubérculos e raízes", ("01916",)),
    "A104": ("Açúcares e doces", ("10921", "10937")),
    "A105": ("Legumes e verduras", ("01916",)),
    "A106": ("Frutas", ("01917", "01919")),
    "A107": ("Carnes e pescados", ("10911", "10912", "10914", "02802")),
    "A108": ("Aves e ovos", ("10913", "01924")),
    "A109": ("Leites e derivados", ("10915", "10916")),
    "A110": ("Panificados", ("10935",)),
    "A111": ("Óleos e gorduras", ("10932",)),
    "A112": ("Bebidas e infusões", ("11001", "10933")),
    "A113": ("Enlatados e conservas", ("10931",)),
    "A114": ("Sal e condimentos", ("10937",)),
    "A115": ("Alimentos preparados", ("10937",)),
    "A116": ("Outros alimentos", ("10937",)),
    # Alimentação fora do domicílio
    **{f"A20{i}": ("Comer fora", ("56001",)) for i in range(1, 9)},
    # Habitação
    "1102011": ("Aluguel", ("68001",)),
    "1102012": ("Aluguel não monetário", ("68002",)),
    "110202": ("Condomínio", ("78801",)),
    "1102031": ("Energia elétrica", ("35001",)),
    "1102032": ("Telefone fixo", ("61001",)),
    "1102033": ("Celular", ("61001",)),
    "1102034": ("Pacote de telefone, TV e internet", ("61001",)),
    "1102035": ("Gás doméstico", ("19916",)),
    "1102036": ("Água e esgoto", ("36801",)),
    "1102037": ("Outras taxas e serviços", ("36801",)),
    "110204": ("Manutenção do lar", ("23003", "20923", "16001")),
    "110205": ("Artigos de limpeza", ("20931",)),
    "110206": ("Móveis e artigos do lar", ("31801", "13003")),
    "110207": ("Eletrodomésticos", ("27002", "26003")),
    "110208": ("Consertos do lar", ("94802",)),
    # Vestuário
    "110301": ("Roupa", ("14001",)),
    "110302": ("Roupa", ("14001",)),
    "110303": ("Roupa", ("14001",)),
    "110304": ("Calçados", ("15001",)),
    "110305": ("Joias e bijuterias", ("31802",)),
    "110306": ("Tecidos e armarinhos", ("13002", "13003")),
    # Transporte
    "110401": ("Transporte urbano", ("49002",)),
    "110402": ("Gasolina", ("19912",)),
    "110403": ("Etanol", ("19921",)),
    "110404": ("Manutenção de veículo", ("45001", "22001")),
    "110405": ("Compra de veículo", ("29911",)),
    "110406": ("Viagens", ("51001", "49002", "55001")),
    "110407": ("Outros de transporte", ("52801",)),
    # Higiene
    "110501": ("Higiene", ("20931",)),
    "110502": ("Higiene", ("20931",)),
    "110503": ("Higiene", ("20931",)),
    "110504": ("Higiene", ("20931",)),
    # Saúde
    "110601": ("Remédios", ("21001",)),
    "110602": ("Plano de saúde", ("86921",)),
    "110603": ("Dentista", ("86921",)),
    "110604": ("Consulta médica", ("86921",)),
    "110605": ("Tratamento médico", ("86921",)),
    "110606": ("Cirurgia", ("86921",)),
    "110607": ("Hospitalização", ("86921",)),
    "110608": ("Exames", ("86921",)),
    "110609": ("Material de tratamento", ("21001", "26004")),
    "110610": ("Outros de saúde", ("86921",)),
    # Educação
    "110701": ("Escola", ("85921",)),
    "110702": ("Faculdade", ("85921",)),
    "110703": ("Outros cursos", ("85921",)),
    "110704": ("Livros didáticos", ("58001",)),
    "110705": ("Artigos escolares", ("17002", "31802")),
    "110706": ("Outros de educação", ("85921",)),
    # Recreação e cultura
    "110801": ("Brinquedos e jogos", ("31802",)),
    "110802": ("Celular e acessórios", ("26003",)),
    "110803": ("Livros e revistas", ("58001",)),
    "110804": ("Recreação e esportes", ("90801",)),
    "110805": ("Outros de recreação", ("90801", "31802")),
    # Fumo
    "1109": ("Fumo", ("12001",)),
    # Serviços pessoais
    "111001": ("Cabeleireiro", ("94803",)),
    "111002": ("Manicure", ("94803",)),
    "111003": ("Conserto de artigos pessoais", ("94802",)),
    "111004": ("Outros serviços pessoais", ("94803",)),
    # Despesas diversas
    "111101": ("Jogos e apostas", ("90801",)),
    "111102": ("Correio", ("52802",)),
    "111103": ("Festas", ("56001", "94803")),
    "111104": ("Serviços profissionais", ("69801",)),
    "111105": ("Imóvel de uso ocasional", ("68001",)),
    "111106": ("Outras despesas", ("94803",)),
    # Serviços bancários (fora do consumo na tabela do IBGE, mas levam imposto)
    "1203": ("Tarifas bancárias", ("64801",)),
}
"""{grupo do tradutor da POF: (nome curto, produtos da TRU)}."""


def aliquota_do_grupo(
    produtos: tuple[str, ...], aliquotas: dict[str, float], familias: dict[str, float]
) -> float:
    """A média das alíquotas dos produtos, pesada pelo consumo das famílias em cada um."""
    pesos = [familias.get(p, 0.0) for p in produtos]
    if sum(pesos) <= 0:
        pesos = [1.0] * len(produtos)
    return sum(aliquotas[p] * w for p, w in zip(produtos, pesos, strict=True)) / sum(pesos)
