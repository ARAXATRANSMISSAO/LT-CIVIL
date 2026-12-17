import json,math
P=json.load(open('rxx_planilha_valores.json',encoding='utf-8')); M=json.load(open('rxx_motor_saida.json',encoding='utf-8'))
def pct(a,b):
    if a is None or b is None or isinstance(a,str) or isinstance(b,str): return '—'
    if a==0: return '—' if b==0 else 'inf'
    return f'{(b-a)/abs(a)*100:+.2f}%'
def f(x,n=3):
    if x is None: return '—'
    if isinstance(x,str): return x
    return f'{x:.{n}f}' if abs(x)<1e5 else f'{x:.0f}'
linhas=[]; det=[]
for s in ['I','II','III','IV','V']:
    p=P[s]['planilha']; ma=M[s]['abaco']; me=M[s]['envoltoria']
    comp=[g for g in ma['geotecnia'] if g['tipo']=='Compressão']; trac=[g for g in ma['geotecnia'] if g['tipo']=='Tração']
    # detalhe por hipótese
    for i in range(4):
        c=comp[i]; t=trac[i]
        for nm,pv,mv in [('σméd',p['sig_med'][i],c['sigma_media']),('σborda linear',p['sig_borda'][i],c['sigma_borda_linear']),
                         ('k contato',p['k'][i] if p['k'][i]!='-' else None,c['k_contato']),('σborda (k)',p['sig_borda_k'][i],c['sigma_borda']),
                         ('FS Terzaghi (mín méd/borda linear, planilha)',min(p['FS_terz_med'][i],p['FS_terz_borda'][i]),c['FS_compressao']),
                         ('FS empírico',p['resumo_FScomp2'][i],c['FS_empirico']),
                         ('FS empírico borda c/ k (E22)',p['FS_emp_borda_k'][i],1.3*ma['cel']['B46']/c['sigma_borda']),
                         ('σmín',p['sig_min'][i],c['sigma_min_linear']),('FS desliz.',p['FS_desl'][i],c['FS_deslizamento']),
                         ('Mtomb',p['Mtomb'][i],t['Mtomb']),('Meq',p['Meq'][i],t['Meq']),('FS tomb.',p['FS_tomb'][i],t['FS_tombamento']),
                         ('Mat USBR',p['Mat_usbr'][i],t['Mtomb']),('FS USBR',p['FS_usbr'][i],t['FS_USBR']),
                         ('Qrt',p['Qrt'][i],ma['cel']['B153']),('FS arranc.',p['FS_arr'][i],t['FS_arrancamento']),
                         ('τsd punção',p['pun_tsd'][i],ma['puncao'][i]['tau_sd_kgf_m2']),('FS punção',p['FS_pun'][i],ma['puncao'][i]['FS'])]:
            det.append((s,i+1,nm,pv,mv))
        if 'base' in ma:
            b3=[b for b in ma['base'] if b['marca']=='N3'][i]; b4=[b for b in ma['base'] if b['marca']=='N4'][i]
            for nm,pv,mv in [('N3 Md',p['N3_Md'][i],b3['Md_kgfm']),('N3 Mdmín',p['N3_Mdmin'][i],b3['Mdmin_kgfm']),('N3 d',p['N3_d'][i],b3['d_cm']),('N3 kc',p['N3_kc'][i],b3['kc']),('N3 ks',p['N3_ks'][i],b3['ks']),('N3 As',p['N3_As'][i],b3['As_calc_cm2']),('N3 Asmín',p['N3_Asmin'][i],b3['As_min_cm2']),
                             ('N4 Md',p['N4_Md'][i],b4['Md_kgfm']),('N4 Mdmín',p['N4_Mdmin'][i],b4['Mdmin_kgfm']),('N4 d',p['N4_d'][i],b4['d_cm']),('N4 kc',p['N4_kc'][i],b4['kc']),('N4 ks',p['N4_ks'][i],b4['ks']),('N4 As',p['N4_As'][i],b4['As_calc_cm2']),('N4 Asmín',p['N4_Asmin'][i],b4['As_min_cm2'])]:
                det.append((s,i+1,nm,pv,mv))
        ft=[x for x in ma['fuste'] if x['tipo']=='tracao'][i]; fc=[x for x in ma['fuste'] if x['tipo']=='compressao'][i]
        fte=[x for x in me['fuste'] if x['tipo']=='tracao'][i]; fce=[x for x in me['fuste'] if x['tipo']=='compressao'][i]
        for nm,pv,mv in [('N1 tração Md',p['N1t_Md'][i],ft['Md_adot_kgfm']),('N1 tração ω',p['N1t_omega'][i],ft['omega']),('N1 tração As (ábaco)',p['N1t_As'][i],ft['As_calc_cm2']),('N1 tração As (envoltória)',p['N1t_As'][i],fte['As_calc_cm2']),
                         ('N1 compr. Md',p['N1c_Md'][i],fc['Md_adot_kgfm']),('N1 compr. As (ábaco)',p['N1c2_As'][i],fc['As_calc_cm2']),('N1 compr. As (envoltória)',p['N1c2_As'][i],fce['As_calc_cm2'])]:
            det.append((s,i+1,nm,pv,mv))
    # resumo por aba
    mn=lambda L:min(x for x in L if isinstance(x,(int,float)))
    R=[('σadm Terzaghi (kgf/cm²)',p['sig_adm'][0],ma['cel']['B42']),('Compressão Terzaghi (FScomp1, mín)',mn(p['resumo_FScomp1']),min(c['FS_compressao'] for c in comp)),
       ('Compressão empírica (FScomp2, mín)',mn(p['resumo_FScomp2']),min(c['FS_empirico'] for c in comp)),
       ('Compressão empírica borda c/ k (E22, mín)',mn(p['resumo_FStomb_comp']),min(1.3*ma['cel']['B46']/c['sigma_borda'] for c in comp)),
       ('Arrancamento Biarez (mín)',mn(p['resumo_FSarr']),min(t['FS_arrancamento'] for t in trac)),
       ('Tombamento (E23, mín)',mn(p['resumo_FStomb_trac']),min(t['FS_tombamento'] for t in trac)),
       ('Tombamento USBR (mín)',mn(p['FS_usbr']),min(t['FS_USBR'] for t in trac)),
       ('Deslizamento (mín)',mn(p['resumo_FSdlz']),min(c['FS_deslizamento'] for c in comp)),
       ('Tensão mínima (mín, kgf/cm²)',mn(p['resumo_sig_min']),min(c['sigma_min_linear'] for c in comp)),
       ('Punção (mín)',mn(p['resumo_FSpun']),min(x['FS'] for x in ma['puncao'])),
      ]
    a=p['arm']
    if 'arm_base' in ma:
        ab=ma['arm_base']['N4']
        R+=[('Base N3/N4: As calc máx (cm²)',max(max(p['N3_As']),max(p['N4_As'])),max(b['As_calc_cm2'] for b in ma['base'])),
            ('Base: nº barras/direção',a['N4_n'],ab['n_por_direcao']),('Base: espaçamento (cm)',a['N4_esp'],ab['esp_cm']),('Base: φ (mm)',a['N4_phi'],ab['phi_mm'])]
    else:
        R+=[('Base N3/N4: As calc máx (cm²)',max(max(p['N3_As']),max(p['N4_As'])),None),('Base: nº barras/direção',a['N4_n'],None),('Base: espaçamento (cm)',a['N4_esp'],None),('Base: φ (mm)',a['N4_phi'],None)]
    R+=[('N1: As req (cm²) ábaco',max(max(p['N1t_As']),max(p['N1c2_As']),p['N1_Asmin'][0]),ma['N1']['As_req_cm2']),
        ('N1: nº barras (ábaco)',a['N1_n'],ma['N1']['n']),('N1: nº barras (envoltória)',a['N1_n'],me['N1']['n']),('N1: φ (mm)',a['N1_phi'],ma['N1']['phi_mm']),('N1: espaçamento (cm)',a['N1_esp'],ma['N1']['esp_cm']),
        ('N2: φ (mm)',a['N2_phi'],ma['N2']['phi_mm']),('N2: espaçamento (cm)',a['N2_esp'],ma['N2']['esp_cm']),('N2: Vsw c/15 (kgf)',p['Vsw'][0],[o for o in ma['opcoes_N2'] if o['phi_mm']==a['N2_phi'] and o['esp_cm']==a['N2_esp']][0]['Vsw_kgf']),('N2: As/m ÷ As,mín c/15',p['As_N2'][0]/p['Asmin_N2'][0],[o['As_metro_cm2']/o['As_min_cm2'] for o in ma['opcoes_N2'] if o['phi_mm']==a['N2_phi'] and o['esp_cm']==a['N2_esp']][0]),
        ('N2: Vd máx (kgf)',max(p['Vd']),ma['N2']['Vd_kgf'])]
    for nm,pv,mv in R: linhas.append((s,nm,pv,mv))
with open('tabela_resumo.md','w',encoding='utf-8') as o:
    o.write('| Aba | Verificação | Planilha | Motor | Dif. |\n|---|---|---|---|---|\n')
    for s,nm,pv,mv in linhas: o.write(f'| S-{s} | {nm} | {f(pv)} | {f(mv)} | {pct(pv,mv)} |\n')
with open('tabela_hipoteses.md','w',encoding='utf-8') as o:
    o.write('| Aba | Hip. | Grandeza | Planilha | Motor | Dif. |\n|---|---|---|---|---|---|\n')
    for s,i,nm,pv,mv in det: o.write(f'| S-{s} | {i} | {nm} | {f(pv,4)} | {f(mv,4)} | {pct(pv,mv)} |\n')
