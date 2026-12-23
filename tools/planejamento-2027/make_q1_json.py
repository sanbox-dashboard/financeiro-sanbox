"""Monta data/q1-real.json (realizado + ações) para o painel do 1º tri no GitHub.
Uso: python3 make_q1_json.py <pasta out> <arquivo de ações (db_list as_file) ou -> <saida.json> [<ações de parceiros (db_list as_file)> <data/plano-2027-parceiros.json>]"""
import json, sys, os, datetime
out, acoes_f, dest = sys.argv[1], sys.argv[2], sys.argv[3]
d = {}
for n in ["real_vendas", "real_compras", "real_custos", "real_margem", "em_aberto", "real_caixa", "pag_forn"]:
    p = os.path.join(out, n + ".json")
    d[n] = json.load(open(p))["rows"] if os.path.exists(p) else []
def ler_acoes(f):
    res = []
    for line in open(f, encoding="utf-8"):
        line = line.strip()
        if not line.startswith("{"):
            continue
        o = json.loads(line)
        if "data" in o and "id" in o:
            r = dict(o["data"]); r["id"] = o["id"]; res.append(r)
    return res


acoes = []
if acoes_f != "-" and os.path.exists(acoes_f):
    for line in open(acoes_f, encoding="utf-8"):
        line = line.strip()
        if not line.startswith("{"):
            continue
        o = json.loads(line)
        if "data" in o and "id" in o:
            r = dict(o["data"]); r["id"] = o["id"]; acoes.append(r)
d["acoes"] = sorted(acoes, key=lambda r: (r.get("prazo") or "", r.get("ordem") or 999))
d["atualizado"] = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).strftime("%Y-%m-%d %H:%M")
json.dump(d, open(dest, "w"), ensure_ascii=False, separators=(",", ":"))
print("ok", dest, {k: len(v) for k, v in d.items() if isinstance(v, list)})
if len(sys.argv) > 5 and os.path.exists(sys.argv[4]) and os.path.exists(sys.argv[5]):
    pf = json.load(open(sys.argv[5]))
    pf["acoes"] = ler_acoes(sys.argv[4])
    json.dump(pf, open(sys.argv[5], "w"), ensure_ascii=False, separators=(",", ":"))
    print("ok parceiros", len(pf["acoes"]))
