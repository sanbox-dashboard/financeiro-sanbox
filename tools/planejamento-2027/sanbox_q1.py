"""Painel 1º tri 2027 Sanbox: monta os arquivos de realizado."""
import json, sys, os, collections, datetime, re, unicodedata

IN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
MESES = ["2027-01", "2027-02", "2027-03"]
HOJE = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3)))


def load_values(name):
    s = open(os.path.join(IN, name), encoding="utf-8").read()
    obj = json.JSONDecoder().raw_decode(s[s.index("{"):])[0]
    return obj.get("values", [])


def num(x):
    x = (x or "").strip()
    if not x:
        return 0.0
    if "," in x and "." in x:
        x = x.replace(".", "").replace(",", ".")
    elif "," in x:
        x = x.replace(",", ".")
    try:
        return float(x)
    except ValueError:
        return 0.0


def mdy(x):
    try:
        m, d, y = x.strip().split("/")
        return datetime.date(int(y), int(m), int(d))
    except Exception:
        return None


CANAL = {"Mercado Livre": "Mercado Livre", "Amazon": "Amazon", "Amazon Fulfillment": "Amazon",
         "Shopee": "Shopee", "Magazine Luiza": "Magalu", "Casas Bahia Marketplace": "Casas Bahia",
         "Carrefour": "Carrefour", "TikTok Shop": "TikTok Shop", "AliExpress": "AliExpress",
         "Aliexpress": "AliExpress", "Loja Integrada": "Site próprio", "": "Outlet / RMA"}

FORN = [("MUELLER", "Mueller"), ("ALPUNTO", "Imbera"), ("IMBERA", "Imbera"), ("REISTAR", "Amvox"),
        ("AMVOX", "Amvox"), ("ATLAS", "Atlas"), ("MULTILASER", "Multilaser"), ("BRITANIA", "Philco"),
        ("PHILCO", "Philco"), ("PANASONIC", "Panasonic"), ("FISCHER", "Fischer"), ("ITATIAIA", "Itatiaia"),
        ("ESMALTEC", "Esmaltec"), ("SPRINGER", "Midea"), ("CARRIER", "Midea"), ("MIDEA", "Midea"),
        ("ELECTROLUX", "Electrolux"), ("GAZIN", "Gazin"), ("MERCADOMOVEIS", "Mercado Moveis"),
        ("MERCADO MOVEIS", "Mercado Moveis"), ("HAIER", "Haier"), ("DAKO", "Dako")]


def forn(nome):
    n = (nome or "").upper()
    for k, v in FORN:
        if k in n:
            return v
    return "Outros"


def dump(name, rows, meta=None):
    json.dump({"rows": rows, "meta": meta or []}, open(os.path.join(OUT, name), "w"), ensure_ascii=False)


atualizado = HOJE.strftime("%Y-%m-%d %H:%M")

# ---------- Vendas por canal (Tiny, sem cancelados) ----------
a, b, c = load_values("pedidos_canal.json"), load_values("pedidos_valor.json"), load_values("pedidos_sit.json")
nf = load_values("pedidos_nf.json")
vend = collections.defaultdict(lambda: [0.0, 0, 0.0])
ultimo = None
for i in range(1, len(c)):
    row = (c[i] + ["", "", ""])[:3]
    if row[0] in ("Cancelado", "Dados incompletos"):
        continue
    d = mdy(row[2])
    if not d:
        continue
    mes = d.strftime("%Y-%m")
    if mes not in MESES:
        continue
    ch = CANAL.get((a[i][0] if i < len(a) and a[i] else "").strip(), "Outros")
    val = num(b[i][0]) if i < len(b) and b[i] else 0
    vend[(mes, ch)][0] += val
    vend[(mes, ch)][1] += 1
    if i < len(nf) and nf[i] and nf[i][0].strip() not in ("", "0"):
        vend[(mes, ch)][2] += val
    ultimo = max(ultimo, d) if ultimo else d
rows = [{"mes": k[0], "canal": k[1], "realizado": round(v[0], 2), "pedidos": v[1], "faturado": round(v[2], 2)} for k, v in sorted(vend.items())]
dump("real_vendas.json", rows, [{"label": "Atualizado", "value": atualizado},
                               {"label": "Último pedido", "value": ultimo.isoformat() if ultimo else ""}])

# ---------- Reclassificação automática da DRE Sanbox (equipe do galpão e benefícios do ES vão para Galpão) ----------
def sem(t): return re.sub(r'\s+',' ',''.join(c for c in unicodedata.normalize('NFD',str(t or '')) if unicodedata.category(c)!='Mn').lower()).strip()
AUTO=[('capitacao','Ourocap'),('capitalizacao ourocap','Ourocap'),('ourocap','Ourocap'),('parcela hedge','Importacao'),('arminter comercio exterior','Importacao'),('t v v terminal de vila velha','Importacao'),('milcred fomento comercial','Importacao'),('duimpweb solucoes em comercio exterior','Importacao'),('cambio','Importacao'),('ouribank','Importacao'),('retencao imposto de renda','Importacao'),('tarifa envio ope','Importacao'),('antropic claude','Gatewary'),('anthropic','Gatewary'),('openai','Gatewary'),('apple pay','Gatewary'),('grupo olx','Marketing'),('rio express cargas','Frete Venda'),('bem brazil distribuidora','Insumos Galpao'),('review paletes','Insumos Galpao'),('decora art gesso','Ativo Imobilizado'),('homenow','Ativo Imobilizado'),('home now','Ativo Imobilizado'),('wellhub','Wellhub'),('graziele vieira santos','Servicos Gerais'),('alianca do b','Seguro Galpao'),('facilitymais consultoria','Importacao'),('salario rodrigo de almeida alcantara','Salario Funcionarios Galpao'),('salario welton rocha almeida','Salario Funcionarios Galpao'),('salario caio loureiro kruger','Salario Funcionarios Galpao'),('salario carlos eduardo almeida da silva','Salario Funcionarios Galpao'),('salario kevelin ericson dos santos de lima','Salario Funcionarios Galpao'),('salario kennedy eric','Salario Funcionarios Galpao'),('salario washington jose de oliveira junior','Salario Funcionarios Galpao')]
BEN={'Plano de Saude','Vale Transporte','Vale Alimentacao'}
EQ=re.compile(r'welton|washington|caio loureiro|rodrigo de almeida|carlos eduardo almeida|kevelin|kennedy eric')
def benES(nome,hist):
    n=sem(nome); h=str(hist or '')
    return bool(re.search(r'(^|[^A-Za-z])ES([^A-Za-z]|$)',h) or re.match(r'qualisaude|sindicato das empresas de transporte',n) or EQ.search(n) or EQ.search(sem(h)))
def ecat(cat,nome,hist):
    n=sem(nome)
    for p,c in AUTO:
        if n.startswith(p): cat=c; break
    if cat in BEN and benES(nome,hist): cat='Beneficios Galpao'
    return cat


# ---------- Custos fixos por grupo (como a DRE Sanbox: categoria da planilha 1AZ2, competência da planilha 1d4OR) ----------
cfg = json.load(open(os.path.join(IN, "dre_config.json")))["cfg"]
catg = {k.strip(): g for k, g in cfg["catGroup"].items()}
GRUPO = {"g_pes": "Pessoal", "g_gal": "Galpão", "g_soc": "Retirada de sócios",
         "g_gat": "Gateway, sistemas e tarifas", "g_mkt": "Marketing e comissões", "g_imp": "Impostos operacionais",
         "g_adm": "Administrativo e serviços", None: "Sem grupo"}
ids, old = load_values("contas_ids.json"), load_values("contas.json")
H = old[0]
ix = {h: i for i, h in enumerate(H)}
compmap = {}
for i in range(1, min(len(ids), len(old))):
    if ids[i]:
        cc = (old[i] + [""] * len(H))[ix["conta_competencia"]].strip()
        if len(cc) == 7:
            compmap[ids[i][0].strip()] = cc
for k, mv in (cfg.get("lineMoves") or {}).items():
    if mv.get("comp"):
        compmap[k] = mv["comp"]
v = load_values("contas2.json")
H = v[0]
ix = {h: i for i, h in enumerate(H)}
custos = collections.defaultdict(float)
aberto_forn = collections.defaultdict(float)
apagar = collections.defaultdict(float)
hoje = HOJE.date()
for r in v[1:]:
    r = r + [""] * (len(H) - len(r))
    sit = r[ix["situacao"]].strip().lower()
    if "cancel" in sit:
        continue
    cat = ecat(r[ix["categoria_descricao"]].strip(), r[ix["contato_nome"]], r[ix["historico"]])
    g = catg.get(cat)
    val = num(r[ix["valor"]]) + num(r[ix["multa"]]) + num(r[ix["juros"]])
    pg = num(r[ix["valorpago"]])
    comp = compmap.get(r[ix["id"]].strip())
    if comp:
        mes = comp[3:] + "-" + comp[:2]
        if mes in MESES and (g in GRUPO or g is None):
            custos[(mes, GRUPO[g])] += (pg if pg > 0 else val) if sit == "pago" else val
# em aberto e a pagar: planilha 1d4OR (a 1AZ2 traz títulos antigos ainda como abertos)
H = old[0]
ix = {h: i for i, h in enumerate(H)}
for r in old[1:]:
    r = r + [""] * (len(H) - len(r))
    if r[ix["conta_situacao"]] != "aberto":
        continue
    cat = r[ix["conta_categoria"]].strip()
    ab = num(r[ix["valor_aberto"]]) or num(r[ix["conta_saldo"]]) or num(r[ix["conta_valor"]])
    if cat in ("Fornecedores", "Ordem de Compra"):
        aberto_forn[forn(r[ix["cliente_nome"]])] += ab
    venc = mdy(r[ix["conta_vencimento"]])
    if venc:
        dias = (venc - hoje).days
        faixa = "Vencido" if dias < 0 else "Próximos 30 dias" if dias <= 30 else "31 a 60 dias" if dias <= 60 else None
        if faixa:
            tipo = "Fornecedores" if cat in ("Fornecedores", "Ordem de Compra") else "Demais contas"
            apagar[(faixa, tipo)] += ab
dump("real_custos.json", [{"mes": k[0], "grupo": k[1], "realizado": round(x, 2)} for k, x in sorted(custos.items())],
     [{"label": "Atualizado", "value": atualizado}])
dump("em_aberto.json", [{"fornecedor": k, "em_aberto": round(x, 2)} for k, x in sorted(aberto_forn.items())],
     [{"label": "Atualizado", "value": atualizado}])
ordem = ["Vencido", "Próximos 30 dias", "31 a 60 dias"]
# ---------- Caixa no fim do mês (Fluxo de Caixa Sanbox, célula ao lado de "Saldo Final") ----------
cx = []
p = os.path.join(IN, "caixa_meses.json")
if os.path.exists(p):
    for item in json.load(open(p)):
        vals = item.get("values") or []
        if isinstance(vals, dict):
            vals = vals.get("values") or []
        saldo = None
        for row in vals:
            for k, cell in enumerate(row[:-1]):
                if str(cell).strip().lower() == "saldo final":
                    saldo = num(str(row[k + 1]))
        if saldo is not None and item.get("mes") in MESES:
            cx.append({"mes": item["mes"], "caixa_fluxo": round(saldo, 2), "aba": item.get("aba", "")})
dump("real_caixa.json", cx, [{"label": "Atualizado", "value": atualizado}])

# ---------- Pagamento a fornecedores já lançado em 2027 (a pagar no Tiny + parcelas das OCs em andamento) ----------
PERFIL = [0.2507, 0.356, 0.2831, 0.0558, 0.0427, 0.0117]
MESES_ANO = ["2027-%02d" % m for m in range(1, 13)]
def pag_forn(old, ocs, num, mdy):
    lanc = {m: 0.0 for m in MESES_ANO}; ocp = {m: 0.0 for m in MESES_ANO}
    H = old[0]; ix = {h: i for i, h in enumerate(H)}
    for r in old[1:]:
        r = r + [""] * (len(H) - len(r))
        if r[ix["conta_situacao"]] != "aberto" or r[ix["conta_categoria"]].strip() not in ("Fornecedores", "Ordem de Compra"):
            continue
        v = mdy(r[ix["conta_vencimento"]])
        if v and v.strftime("%Y-%m") in lanc:
            lanc[v.strftime("%Y-%m")] += num(r[ix["valor_aberto"]]) or num(r[ix["conta_saldo"]]) or num(r[ix["conta_valor"]])
    H = ocs[0]; ix = {h: i for i, h in enumerate(H)}
    for r in ocs[1:]:
        r = r + [""] * (len(H) - len(r))
        if r[ix["situacao"]] != "3":
            continue
        d = mdy(r[ix["data"]]); base = max(d.strftime("%Y-%m"), "2027-01") if d else "2027-01"
        y, m = map(int, base.split("-")); val = num(r[ix["totalpedidocompra"]])
        for k, p in enumerate(PERFIL, start=1):
            mm = m + k; yy = y + (mm - 1) // 12; mm = (mm - 1) % 12 + 1
            key = "%d-%02d" % (yy, mm)
            if key in ocp: ocp[key] += val * p
    return [{"mes": m, "lancado": round(lanc[m], 2), "oc_parcelas": round(ocp[m], 2), "real": round(lanc[m] + ocp[m], 2)} for m in MESES_ANO]

dump("pag_forn.json", pag_forn(old, load_values("ocs.json"), num, mdy), [{"label": "Atualizado", "value": atualizado}])

# ---------- Compras: OCs emitidas no trimestre (Tiny, sem canceladas) ----------
o = load_values("ocs.json")
H = o[0]
ix = {h: i for i, h in enumerate(H)}
comp = collections.defaultdict(lambda: [0.0, 0])
for r in o[1:]:
    r = r + [""] * (len(H) - len(r))
    if r[ix["situacao"]] == "2":
        continue
    d = mdy(r[ix["data"]])
    if not d or d.strftime("%Y-%m") not in MESES:
        continue
    k = (d.strftime("%Y-%m"), forn(r[ix["contato_nome"]]))
    comp[k][0] += num(r[ix["totalpedidocompra"]])
    comp[k][1] += 1
dump("real_compras.json", [{"mes": k[0], "fornecedor": k[1], "valor": round(x[0], 2), "ocs": x[1]}
                           for k, x in sorted(comp.items())], [{"label": "Atualizado", "value": atualizado}])

# ---------- Margem por pedido (GE Finance) ----------
ge = json.load(open(os.path.join(IN, "ge_meses.json")))
rows = []
for item in ge:
    t = item.get("totals") or {}
    venda = t.get("totalSale") or 0
    if not venda or item.get("mes") not in MESES:
        continue
    rows.append({"mes": item["mes"], "venda_ge": round(venda, 2),
                 "custo_pct": round(100 * (t.get("productCost") or 0) / venda, 2),
                 "comissao_pct": round(100 * (t.get("commission") or 0) / venda, 2),
                 "margem_pct": t.get("marginPercent")})
dump("real_margem.json", rows, [{"label": "Atualizado", "value": atualizado}])
print("ok", atualizado)
