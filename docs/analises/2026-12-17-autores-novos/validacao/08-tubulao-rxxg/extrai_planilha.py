# Extrai da planilha RXXg (valores em cache) as entradas e resultados de cada TEMPLATE-T-*
import pickle, json, sys
F,V=pickle.load(open(r"C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/validacao/tubulao-rxxg/wb.pkl",'rb'))
ent = dict(N='B5',cat='B6',agua='B7',gamma='B11',phi='B12',cu='B13',s='B14',tcs='B15',fck='B16',fyk='B17',gc='B18',gcsub='B19',cob='B23',
  La='L5',Lb='L6',Lf='L7',Db='L8',D='L9',Gmin='L10',Gmax='L11',e1='L12',Lent_cb='L13',L_sb='M13',Lfeq='L17',Dc='L25',cond='L26',
  Pfm_cb='L22',PfM_cb='L23',PS='L24',Pfm_sb='M22',PfM_sb='M23',gf_geo='F14',gf_est='F15',
  C='F5',HTC='F6',HLC='F7',HRC='F8',T='F10',HRT='F13',material_arr='B98',sobrecarga='B99',material_tomb='B158',material_fuste='B239',
  bitola_n1='I246',bitola_n2='H280',esp_n2='J280',metodo_comp='B43')
res = dict(FScomp_cb_resumo='F17',FScomp_sb_resumo='F23',FSarr_cb_resumo='F18',FSarr_sb_resumo='F24',FStomb_mod_cb='F19',FStomb_broms_cb='F20',FStomb_mod_sb='F25',FStomb_broms_sb='F26',
  cat1_ger_B116='B116',cat1_loc_H126='H126',cat2_arg_B142='B142',cat2_loc_H149='H149',cat2_areia_B154='B154',sb_O116='O116',sb_Qrt_O115='O115',
  cb_Qbase_H137='H137',cb_Qfuste_H146='H146',cb_Qrt_H148='H148',cb_m_H135='H135',cb_M_H136='H136',
  tomb_nc_Md_cb='B222',tomb_nc_Mr_cb='B223',tomb_nc_FS_cb='B224',tomb_nc_Md_sb='I222',tomb_nc_Mr_sb='I223',tomb_nc_FS_sb='I224',
  broms4_f='B230',broms4_g='B231',broms4_L='B232',broms4_FS_cb='B233',broms4_FS_sb='B234',
  Md_comp='B247',Md_trac='B264',As_comp='B255',Asmin='B256',As_trac='B272',n_barras='G246',As_adot='H247',
  Vd='B279',VRd2='B282',FS_VRd2='B283',Vsw='B284',Vc='B285',VRd3='B286',FS_VRd3='B287',Asw='B290',Aswmin='B292',FS_Asw='B293',
  DQ_cb='B61',DQ_sb='I61')
out={}
for t in ['I','II','III','IV','V']:
    sh='TEMPLATE-T-'+t
    out[t]={'entradas':{k:V.get((sh,c)) for k,c in ent.items()},'resultados':{k:V.get((sh,c)) for k,c in res.items()}}
json.dump(out,open(r"C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/validacao/tubulao-rxxg/rxxg_planilha_valores.json",'w',encoding='utf-8'),indent=1,ensure_ascii=False,default=str)
import pprint
for t in out:
    print('=====',t); print(json.dumps(out[t]['entradas'],ensure_ascii=False,default=str))
    print(json.dumps(out[t]['resultados'],ensure_ascii=False,default=str))
