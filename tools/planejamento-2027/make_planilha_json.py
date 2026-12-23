import openpyxl, json, datetime, sys
src, dest = sys.argv[1], sys.argv[2]
wb=openpyxl.load_workbook(src,data_only=True)
ORDER=['Resumo','Decisões','Premissas','Vendas','DRE 2027','Custos fixos 2027','Compras','Orçamento de caixa 2027','Fornecedores','Cartões','Caixa e a pagar','Pendências']
def br(n,dec=0): return f"{abs(n):,.{dec}f}".replace(',','X').replace('.',',').replace('X','.')
def show(c):
    v=c.value
    if v is None: return ''
    if isinstance(v,bool): return 'Sim' if v else 'Não'
    if isinstance(v,(datetime.datetime,datetime.date)): return v.strftime('%d/%m/%Y')
    if isinstance(v,(int,float)):
        f=c.number_format or 'General'
        if '%' in f:
            dec=1 if '0.0' in f else (2 if '0.00' in f else 0)
            return ('-' if v<0 else '')+br(v*100,dec)+'%'
        if f=='General':
            s=br(v) if float(v).is_integer() or abs(v)>=1000 else br(v,2)
            return ('-' if v<0 else '')+s
        dec=2 if '0.00' in f else (1 if '0.0' in f else 0)
        if v==0 and ';-' in f.replace(' ',''): return '-'
        s=br(v,dec)
        if v<0: return '('+s+')' if '(' in f else '-'+s
        return s
    return str(v)
out=[]
for name in ORDER:
    if name not in wb.sheetnames: continue
    ws=wb[name]; rows=[]
    for r in ws.iter_rows(min_row=1,max_row=ws.max_row):
        cells=[[show(c),1 if (c.font and c.font.b) else 0,1 if isinstance(c.value,(int,float)) and not isinstance(c.value,bool) else 0,1 if isinstance(c.value,(int,float)) and not isinstance(c.value,bool) and c.value<0 else 0] for c in r[:ws.max_column]]
        while cells and cells[-1][0]=='': cells.pop()
        rows.append(cells)
    while rows and not rows[-1]: rows.pop()
    out.append({'nome':name,'linhas':rows,'ncol':max((len(x) for x in rows),default=0)})
agora=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))).strftime('%d/%m/%Y %H:%M')
json.dump({'planilha':out,'gerado':agora},open(dest,'w'),ensure_ascii=False,separators=(',',':'))
print('ok',[s['nome'] for s in out])
