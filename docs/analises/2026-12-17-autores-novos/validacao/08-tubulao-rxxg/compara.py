# Compara planilha RXXg (valores em cache + réplica das fórmulas de compressão, que estão desligadas porque B43 = "D&Q")
# com a saída dos motores do programa (rxxg_motor_saida.json). Gera rxxg_tabela.md.
import json, math, contextlib, io, importlib.util
D=r"C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/validacao/tubulao-rxxg/"
P=json.load(open(D+"rxxg_planilha_valores.json",encoding='utf-8'))
O=json.load(open(D+"rxxg_motor_saida.json",encoding='utf-8'))
spec=importlib.util.spec_from_file_location("m",r"C:/Users/ana.urnauer/OneDrive - ARAXA/Área de Trabalho/CLAUDE/meu-site/motor/tubulao_sem_base.py")
mod=importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(mod)
R=math.radians
def pct(p,m):
    if p is None or m is None or isinstance(p,str) or isinstance(m,str): return "—"
    if p==0: return "—"
    return f"{(m/p-1)*100:+.2f}%"
def f(x,n=3):
    if x is None: return "—"
    if isinstance(x,str): return x
    return f"{x:.{n}f}"
def comp_planilha(e):
    t=math.tan(R(e['phi'])); Nq=2.7**(3.14*t)*math.tan(R(45+e['phi']/2))**2; Nc=(Nq-1)/t; Ng=2*(Nq+1)*t; Sq=1+t; Sc=1+Nq/Nc; Sg=.6
    cb_adm=(e['cu']*Nc*Sc+e['gamma']*e['Lent_cb']*Nq*Sq+.5*e['gamma']*e['Db']*Ng*Sg)/1e4/3
    sb_adm=(e['cu']*Nc*Sc+e['gamma']*e['L_sb']*Nq*Sq+.5*e['gamma']*e['D']*Ng*Sg)/1e4/3
    C=e['C']*e['gf_geo']
    cb_sc=(e['PfM_cb']+C-3.14*e['D']*(e['Lent_cb']-1.5*e['D'])*1e4*e['tcs'])/(3.14*e['Db']**2/4*1e4)
    sb_sc=(e['PfM_sb']+C-3.14*e['D']*e['L_sb']*1e4*e['tcs'])/(3.14*e['D']**2/4*1e4)
    semi=e['N']/3
    return dict(Nq=Nq,cb_adm=cb_adm,cb_adot=min(cb_adm,6),sb_adm=sb_adm,sb_adot=min(sb_adm,6),cb_sc=cb_sc,sb_sc=sb_sc,semi=semi,
                cb_FS_terz=min(cb_adm,6)/cb_sc,sb_FS_terz=min(sb_adm,6)/sb_sc,cb_FS_semi=semi/cb_sc,sb_FS_semi=semi/sb_sc)
L=[]; w=L.append
CP={}
for s in P:
    e=P[s]['entradas']; r=P[s]['resultados']; cp=comp_planilha(e); CP[s]=cp
    msb=O['tubulao_sem_base']['autores'][s]; mcb=O['tubulao_com_base']['autores'][s]
    def det(a,k):
        v=a.get(k,{}); return v.get('detalhe',{}) if 'erro' not in v else {}
    def cam(a,k):
        v=a.get(k,{}); return v.get('campos',{}) if 'erro' not in v else {}
    def fs(a,k):
        v=a.get(k,{}); return v.get('erro','ERRO')[:60] if 'erro' in v else v.get('fs')
    w(f"\n### TEMPLATE-T-{s}  (N={e['N']}, γ={e['gamma']}, φ={e['phi']}°, cu={e['cu']} kgf/m², tcs={e['tcs']}; D={e['D']} m, Db={e['Db']} m, Lent c/b={e['Lent_cb']} m, L s/b={e['L_sb']} m, G={e['Gmin']}/{e['Gmax']} m; material tomb./fuste={e['material_tomb']}/{e['material_fuste']})\n")
    w("| Verificação | Grandeza | Planilha RXXg | Motor | Dif. (motor/planilha) |")
    w("|---|---|---|---|---|")
    # compressão
    dc=det(msb,'compressao'); dcb=det(mcb,'compressao')
    w(f"| Compressão Terzaghi s/ base | σadm (kgf/cm²) — réplica I55 | {f(cp['sb_adm'],2)} | {f(dc.get('sigma_adm_kgf_cm2'),2)} | {pct(cp['sb_adm'],dc.get('sigma_adm_kgf_cm2'))} |")
    w(f"| Compressão Terzaghi s/ base | σsol (kgf/cm²) — réplica I48 | {f(cp['sb_sc'],3)} | {f(dc.get('sigma_sol_kgf_cm2'),2)} | {pct(cp['sb_sc'],dc.get('sigma_sol_kgf_cm2'))} |")
    w(f"| Compressão Terzaghi s/ base | FS = σadm,adot/σsol (planilha: F23 → #REF!) | {f(cp['sb_FS_terz'],2)} | {f(fs(msb,'compressao'),2)} | {pct(cp['sb_FS_terz'],fs(msb,'compressao'))} |")
    w(f"| Compressão Terzaghi c/ base | σadm (kgf/cm²) — réplica B55 (H = Lent) | {f(cp['cb_adm'],2)} (adot. {f(cp['cb_adot'],2)}) | {f(dcb.get('sigma_adm_kgf_cm2'),2)} | {pct(cp['cb_adm'],dcb.get('sigma_adm_kgf_cm2'))} |")
    w(f"| Compressão Terzaghi c/ base | σsol (kgf/cm²) — réplica B48 | {f(cp['cb_sc'],3)} | {f(dcb.get('sigma_sol_kgf_cm2'),2) if dcb else fs(mcb,'compressao')} | {pct(cp['cb_sc'],dcb.get('sigma_sol_kgf_cm2'))} |")
    w(f"| Compressão Terzaghi c/ base | FS = σadm,adot/σsol (planilha: F17 → #REF!) | {f(cp['cb_FS_terz'],2)} | {f(fs(mcb,'compressao'),2)} | {pct(cp['cb_FS_terz'],fs(mcb,'compressao'))} |")
    w(f"| Compressão semi-empírico s/ base | FS = (N/3)/σsol — réplica I57 | {f(cp['sb_FS_semi'],2)} | sem autor | — |")
    w(f"| Compressão semi-empírico c/ base | FS = (N/3)/σsol — réplica B57 | {f(cp['cb_FS_semi'],2)} | sem autor | — |")
    # arrancamento
    da=det(msb,'arrancamento'); dab=det(mcb,'arrancamento')
    w(f"| Arrancamento s/ base (Biarez) | Qrt (kgf) O115 | {f(r['sb_Qrt_O115'],0)} | {f(da.get('Qrt_kgf'),0)} | {pct(r['sb_Qrt_O115'],da.get('Qrt_kgf'))} |")
    w(f"| Arrancamento s/ base (Biarez) | FS O116 = F24 | {f(r['sb_O116'],3)} | {f(fs(msb,'arrancamento'),2)} | {pct(r['sb_O116'],fs(msb,'arrancamento'))} |")
    w(f"| Arrancamento c/ base cat. 2 localizada | Qbase H137 | {f(r['cb_Qbase_H137'],0)} | {f(dab.get('Qbase_kgf'),0)} | {pct(r['cb_Qbase_H137'],dab.get('Qbase_kgf'))} |")
    w(f"| Arrancamento c/ base cat. 2 localizada | Qfuste H146 | {f(r['cb_Qfuste_H146'],0)} | {f(dab.get('Qfuste_kgf'),0)} | {pct(r['cb_Qfuste_H146'],dab.get('Qfuste_kgf'))} |")
    w(f"| Arrancamento c/ base cat. 2 localizada | Pp,mín L22 | {f(e['Pfm_cb'],0)} | {f(dab.get('Pp_min_kgf'),0)} | {pct(e['Pfm_cb'],dab.get('Pp_min_kgf'))} |")
    w(f"| Arrancamento c/ base cat. 2 localizada | FS H149 = F18 | {f(r['cat2_loc_H149'],3)} | {f(fs(mcb,'arrancamento'),2)} | {pct(r['cat2_loc_H149'],fs(mcb,'arrancamento'))} |")
    w(f"| Arrancamento c/ base — outros ramos (sem equivalente no motor) | cat.1 ger. B116 / cat.1 loc. H126 / cat.2 argila B142 / cat.2 areia B154 | {f(r['cat1_ger_B116'],2)} / {f(r['cat1_loc_H126'],2)} / {f(r['cat2_arg_B142'],2)} / {f(r['cat2_areia_B154'],2)} | — | — |")
    # tombamento
    dt=det(msb,'tomb_broms_planilha'); dtb=det(mcb,'tomb_broms_planilha')
    w(f"| Tombamento Broms planilha (não-coesivo) s/ base | Md I222 / Mr I223 | {f(r['tomb_nc_Md_sb'],0)} / {f(r['tomb_nc_Mr_sb'],0)} | {f(dt.get('Md_kgfm'),0)} / {f(dt.get('Mr_kgfm'),0)} | {pct(r['tomb_nc_Mr_sb'],dt.get('Mr_kgfm'))} (Mr) |")
    w(f"| Tombamento Broms planilha (não-coesivo) s/ base | FS I224 | {f(r['tomb_nc_FS_sb'],3)} | {f(fs(msb,'tomb_broms_planilha'),2)} | {pct(r['tomb_nc_FS_sb'],fs(msb,'tomb_broms_planilha'))} |")
    w(f"| Tombamento Broms planilha (não-coesivo) c/ base | Md B222 / Mr B223 | {f(r['tomb_nc_Md_cb'],0)} / {f(r['tomb_nc_Mr_cb'],0)} | {f(dtb.get('Md_kgfm'),0)} / {f(dtb.get('Mr_kgfm'),0)} | {pct(r['tomb_nc_Mr_cb'],dtb.get('Mr_kgfm'))} (Mr) |")
    w(f"| Tombamento Broms planilha (não-coesivo) c/ base | FS B224 | {f(r['tomb_nc_FS_cb'],3)} | {f(fs(mcb,'tomb_broms_planilha'),2)} | {pct(r['tomb_nc_FS_cb'],fs(mcb,'tomb_broms_planilha'))} |")
    # Broms seção 4 x broms_livro
    H=max(e['HRC'],e['HRT'])
    hu_sb=mod.hu_argila_curta(e['cu'],e['D'],e['L_sb'],e['Gmax']); hu_cb=mod.hu_argila_curta(e['cu'],e['D'],e['Lent_cb'],e['Gmax'])
    bl=det(msb,'tomb_broms_livro'); blb=det(mcb,'tomb_broms_livro')
    w(f"| Tombamento Broms seção 4 (argila, estaca curta) | Lreq B232 (m) | {f(r['broms4_L'],2)} | mesmo equilíbrio (eq. 15.83-85) | — |")
    w(f"| Tombamento Broms seção 4 s/ base | FS = Lent/Lreq B234 ↔ motor argila curta Hu/H (sem γf) | {f(r['broms4_FS_sb'],3)} | {f(hu_sb/H,3)} | método de FS diferente |")
    w(f"| Tombamento Broms seção 4 c/ base | FS = Lent/Lreq B233 ↔ motor argila curta Hu/H (sem γf) | {f(r['broms4_FS_cb'],3)} | {f(hu_cb/H,3)} | método de FS diferente |")
    w(f"| Tombamento broms_livro (motor, FS oficial = Hu/(γf·H), menor areia/argila, curta/longa) | s/ base ; c/ base | — | {f(fs(msb,'tomb_broms_livro'),3)} ({bl.get('modelo_solo','')}, {bl.get('caso','')}) ; {f(fs(mcb,'tomb_broms_livro'),3)} ({blb.get('caso','')}) | — |")
    # estribos
    ce=cam(msb,'estribos')
    w(f"| Estribos N2 | Vd B279 | {f(r['Vd'],1)} | {f(ce.get('Vd_kgf'),1)} | {pct(r['Vd'],ce.get('Vd_kgf'))} |")
    w(f"| Estribos N2 | VRd2 B282 | {f(r['VRd2'],0)} | {f(ce.get('Vrd2_kgf'),0)} | {pct(r['VRd2'],ce.get('Vrd2_kgf'))} |")
    w(f"| Estribos N2 | Vc B285 | {f(r['Vc'],0)} | {f(ce.get('Vc_kgf'),0)} | {pct(r['Vc'],ce.get('Vc_kgf'))} |")
    w(f"| Estribos N2 | Vsw Ø6,3 c/15 B284 | {f(r['Vsw'],0)} | {f(ce.get('Vsw_phi6_3_15cm_kgf'),0)} | {pct(r['Vsw'],ce.get('Vsw_phi6_3_15cm_kgf'))} |")
    adot = f"Ø{ce.get('bitola_estribo_adotada_mm')} c/{ce.get('espacamento_estribo_adotado_cm')}" if ce else fs(msb,'estribos')
    w(f"| Estribos N2 | estribo adotado | Ø{e['bitola_n2']} c/{e['esp_n2']} (fixo) | {adot} | critério diferente |")
    w(f"| Estribos N2 | FS = VRd3/Vd B287 (planilha c/15) ; motor min(VRd2,VRd3)/Vd | {f(r['FS_VRd3'],3)} | {f(ce.get('fs_cisalhamento'),2)} | — |")
    w(f"| Estribos N2 | Asw/Asw,mín B293 | {f(r['FS_Asw'],3)} | não verifica | — |")
    # N1
    cn=cam(msb,'n1_envoltoria'); cnb=cam(mcb,'n1_envoltoria')
    w(f"| Armadura N1 | Md compressão B247 (kgf·m) | {f(r['Md_comp'],0)} | {f(cn.get('Md_compressao_kgfm'),0)} | {pct(r['Md_comp'],cn.get('Md_compressao_kgfm'))} |")
    w(f"| Armadura N1 | Md tração B264 (kgf·m) | {f(r['Md_trac'],0)} | {f(cn.get('Md_tracao_kgfm'),0)} | {pct(r['Md_trac'],cn.get('Md_tracao_kgfm'))} |")
    w(f"| Armadura N1 | As calc. compressão B255 / tração B272 (cm²) | {f(r['As_comp'],2)} / {f(r['As_trac'],2)} | {f(cn.get('As_calculada_cm2'),2)} (governa {cn.get('caso_governante_n1','')}) | — |")
    w(f"| Armadura N1 | As,mín B256 (cm²) | {f(r['Asmin'],2)} | {f(cn.get('As_minima_cm2'),2)} | {pct(r['Asmin'],cn.get('As_minima_cm2'))} |")
    w(f"| Armadura N1 | barras G246 / As adot. H247 | {r['n_barras']} Ø{e['bitola_n1']} = {f(r['As_adot'],2)} | {cn.get('quantidade_barras')} Ø{cn.get('bitola_longitudinal_mm')} = {f(cn.get('As_adotada_cm2'),2)} | {pct(r['As_adot'],cn.get('As_adotada_cm2'))} |")
open(D+"rxxg_tabela.md","w",encoding='utf-8').write("\n".join(L))
json.dump(CP,open(D+"rxxg_compressao_replica.json","w",encoding='utf-8'),indent=1)
print("\n".join(L))
