import json,sys,io,contextlib,importlib.util,math
M="C:/Users/ana.urnauer/OneDrive - ARAXA/Área de Trabalho/CLAUDE/meu-site/motor/sapata.py"
def motor():
    spec=importlib.util.spec_from_file_location('m',M);m=importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(m)
    return m
def peca(e,met):
    """Roda as partes do motor uma a uma (como calcular_sapata), para não perder tudo quando a base falha."""
    m=motor(); m.METODO_N1=met; m.LANCAMENTO_MXMY='eixo'
    m.COEF_GEO=e['coef_geo'];m.COEF_ESTR=e['coef_estr'];m.MATERIAIS=e['materiais']
    m.CARGAS_COMPRESSAO=e['cargas_compressao'];m.CARGAS_TRACAO=e['cargas_tracao']
    stub=m.calcular_stub(e['stub_sapata']); s=dict(e['solos'][0]); out={'erros':{}}
    out['geo']=m.geometria(s)
    g,cel=m.verificar_geotecnia(s); out['geotecnia']=g.to_dict('records'); out['cel']={k:v for k,v in cel.items() if k!='DET'}
    try:
        b,armb,cb=m.dimensionar_base(s); out['base']=b.to_dict('records'); out['arm_base']=armb
    except Exception as ex: out['erros']['base']=repr(ex)
    n2,op=m.escolher_estribos(s); out['N2']=n2; out['opcoes_N2']=op.to_dict('records')
    with contextlib.redirect_stdout(io.StringIO()):
        f,n1,cf=m.dimensionar_fuste(s,stub,n2['phi_mm'])
    out['fuste']=f.to_dict('records'); out['N1']={k:v for k,v in n1.items() if k not in('envoltoria','mxmy')}
    p,cp=m.verificar_puncao(s,f); out['puncao']=p.to_dict('records')
    return out
def limpa(o):
    if isinstance(o,dict): return {str(k):limpa(v) for k,v in o.items()}
    if isinstance(o,(list,tuple)): return [limpa(v) for v in o]
    try:
        import numpy as np
        if isinstance(o,np.generic): o=o.item()
    except: pass
    if isinstance(o,float) and (math.isinf(o) or math.isnan(o)): return None
    return o
res={}
for s in ['I','II','III','IV','V']:
    e=json.load(open(f'entrada_RXX_S-{s}.json',encoding='utf-8'))
    res[s]={met:peca(e,met) for met in ['abaco','envoltoria']}
    # também o rodar() completo, para registrar o erro de ponta a ponta
    m=motor(); e2=dict(e,metodo_n1='abaco')
    with contextlib.redirect_stdout(io.StringIO()): r=json.loads(m.rodar(json.dumps(e2)))
    res[s]['rodar_erros']=r['erros']
    print(s,res[s]['abaco']['erros'],r['erros'])
json.dump(limpa(res),open('rxx_motor_saida.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
