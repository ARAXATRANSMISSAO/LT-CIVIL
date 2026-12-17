import openpyxl,json,warnings
warnings.filterwarnings('ignore')
R="C:/Users/ana.urnauer/OneDrive - ARAXA/Área de Trabalho/CLAUDE/meu-site/2.0/referencia/"
wb=openpyxl.load_workbook(R+'01b-CCCC-SAPATA - RXX.xlsm',data_only=True)
out={}
cols='BCDE'; hc='EFGH'
for s in ['I','II','III','IV','V']:
    ws=wb['TEMPLATE-S-'+s]; v=lambda k: ws[k].value
    e=dict(tipo='sapata',nome_torre='RXX-S-'+s,tipo_fundacao='S',
      stub_sapata=dict(h_mm=v('N6'),H_mm=v('N7'),enterrado_vertical_mm=v('N8'),nivel_concreto_mm=v('N10'),
          sec_beta=v('N11'),sec_alfa_long=v('N12'),sec_alfa_trans=v('N13')),
      materiais=dict(fck_mpa=v('B15')/10,fck_kgf_cm2=v('B15'),fyk_kgf_cm2=v('B16'),gamma_c=v('B21'),gamma_s=v('B20'),
          gamma_concreto=v('B17'),gamma_aco=v('B19'),cob_cm=v('B22')),
      coef_geo=v('E16'),coef_estr=v('E17'),
      solos=[dict(nome=v('B6'),gamma=v('B10'),phi=v('B11'),coesao=v('B12'),solo_cimento='Não',sigma_adm=v('B13'),gamma_sc=1800,
          A=v('K10'),a=v('K11'),La=round(v('K6'),4),Lb=v('K7'),Lf=v('K9'),gmin=v('K16'),gmax=v('K17'),
          barra_base_mm=v('I217'),barra_fuste_mm=v('I258'),barras_extra_base=v('F217') or 0)],
      geometrias={},
      cargas_compressao=[dict(hipotese=str(v(c+'6')),vertical_kgf=v(c+'7'),transversal_kgf=v(c+'8'),longitudinal_kgf=v(c+'9')) for c in hc],
      cargas_tracao=[dict(hipotese=str(v(c+'11')),vertical_kgf=v(c+'12'),transversal_kgf=v(c+'13'),longitudinal_kgf=v(c+'14')) for c in hc])
    P={}
    for nm,row in [('sig_med',34),('sig_borda',35),('sig_adm',42),('FS_terz_med',43),('FS_terz_borda',45),('sig_emp',46),('FS_emp_med',47),('FS_emp_borda',49),
                   ('k',67),('sig_borda_k',68),('FS_emp_borda_k',70),
                   ('Mt',81),('Mtomb',82),('Meq',83),('FS_tomb',84),('Mat_usbr',88),('Meq_usbr',93),('FS_usbr',94),
                   ('Qrt',153),('FS_arr',154),('sig_min',160),('FS_desl',168),
                   ('N3_q',180),('N3_Md',181),('N3_Mdmin',183),('N3_d',184),('N3_kc',185),('N3_ks',186),('N3_As',187),('N3_Asmin',188),
                   ('N4_q',217),('N4_Md',218),('N4_Mdmin',220),('N4_d',221),('N4_kc',222),('N4_ks',223),('N4_As',224),('N4_Asmin',225),
                   ('N1t_Md',259),('N1t_omega',265),('N1t_As',267),('N1c_Md',275),('N1c_omega',281),('N1c_As',283),('N1_Asmin',284),('N1c2_Mtot',297),('N1c2_As',303),
                   ('Vd',319),('VRd2',323),('Vsw',326),('Vc',327),('As_N2',334),('Asmin_N2',336),
                   ('pun_tsd',349),('pun_tRd2',350),('FS_pun',351)]:
        P[nm]=[ws[c+str(row)].value for c in cols]
    for nm,row in [('FScomp1',19),('FScomp2',20),('FSarr',21),('FStomb_comp',22),('FStomb_trac',23),('sig_min',24),('FSdlz',25),('FSpun',26)]:
        P['resumo_'+nm]=[ws[c+str(row)].value for c in hc]
    P['zona']=[ws[c+'66'].value for c in 'HIJK']; P['k']=[ws[c+'67'].value for c in 'HIJK']; P['sig_borda_k']=[ws[c+'68'].value for c in 'HIJK']; P['FS_emp_borda_k']=[ws[c+'70'].value for c in 'HIJK']
    P['geo']=dict(La=v('K6'),L=v('K13'),PfM=v('K23'),PfMsub=v('K24'),Pfm=v('K25'),PS=v('K26'),Vconc=v('K21'),Dc=v('K14'),cond=v('K15'),lam=v('B252'),curto=v('C252'))
    P['arm']=dict(N3_phi=v('I180'),N3_n=v('G180'),N3_As=v('H181'),N4_n=v('G217'),N4_phi=v('I217'),N4_esp=v('K217'),N4_As=v('H218'),
                  N1_n=v('G258'),N1_phi=v('I258'),N1_esp=v('K258'),N1_As=v('H259'),N2_phi=v('I320'),N2_esp=v('K320'),N2_n=v('G320'),N2_L=v('H322'),F217=v('F217'),F265=v('F265'))
    out[s]=dict(entrada=e,planilha=P)
    json.dump(e,open(f'entrada_RXX_S-{s}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(out,open('rxx_planilha_valores.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
for s in out: print(s, json.dumps(out[s]['entrada']['solos'][0]), out[s]['planilha']['geo'], out[s]['planilha']['arm'])
print(json.dumps(out['I']['entrada']['cargas_compressao']),json.dumps(out['V']['entrada']['cargas_tracao']))
