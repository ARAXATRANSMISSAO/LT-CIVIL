# Monta as entradas do programa equivalentes às abas TEMPLATE-T-I..V da planilha RXXg
import json, copy
D=r"C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/validacao/tubulao-rxxg/"
P=json.load(open(D+"rxxg_planilha_valores.json",encoding='utf-8'))
NOMES=['I','II','III','IV','V']
stub={"codigo":"RXXg-MS2L","altura_real_mm":678,"altura_vertical_mm":669,"altura_enterrada_mm":2270,"espessura_mm":15.2,
      "nivel_concreto_mm":20,"secante_beta_real":1.013167,"secante_alfa_transversal":1.008444,"secante_alfa_longitudinal":1.004764,
      "e_real_mm":999,"e_trans_mm":999,"e_long_mm":555,"e_horiz_mm":None}
mat={"fck_mpa":25,"fyk_mpa":500,"gamma_aco":1.15,"gamma_concreto":2.2,"peso_especifico_concreto_kgf_m3":2500,
     "peso_especifico_aco_kgf_m3":7850,"cobrimento_cm":5,"coef_geotecnico":1.1,"coef_estrutural":1.1}
cc=[{"hipotese":str(h),"vertical_kgf":33393,"transversal_kgf":14353,"longitudinal_kgf":13748} for h in (1,2,3,4)]
ct=[{"hipotese":str(h),"vertical_kgf":33393,"transversal_kgf":14353,"longitudinal_kgf":13748} for h in (5,6,7,8)]
arm={"bitolas_longitudinais_disponiveis_mm":[12.5],"bitolas_estribos_disponiveis_mm":[6.3,8],
     "espacamento_longitudinal_min_cm":7,"espacamento_longitudinal_ideal_min_cm":10,"espacamento_longitudinal_ideal_max_cm":12,
     "espacamento_longitudinal_max_cm":15,"espacamentos_estribo_permitidos_cm":[10,15]}
def solo(n,i):
    e=P[n]['entradas']
    return {"nome":n,"gamma_kgf_m3":e['gamma'],"phi_graus":e['phi'],"coesao_kgf_m2":e['cu'],"aderencia_kgf_cm2":e['tcs'],
            "submerso":e['agua']=="Sim","ordem":i}
base={"nome_torre":"MS2L","stub":stub,"materiais":mat,"cargas_compressao":cc,"cargas_tracao":ct,"armaduras":arm,
      "excentricidade_horizontal_mm":0,"acrescimo_nivelamento_n1_m":0.0}
def sb(nomes):
    e=copy.deepcopy(base); e.update(tipo="tubulao_sem_base",tipo_fundacao="T")
    e["solos"]=[solo(n,NOMES.index(n)) for n in nomes]
    e["geometrias"]={n:{"diametro_m":P[n]['entradas']['D'],"comprimento_enterrado_m":P[n]['entradas']['L_sb'],
                        "afloramento_min_m":P[n]['entradas']['Gmin'],"afloramento_max_m":P[n]['entradas']['Gmax']} for n in nomes}
    e["afloramentos_cm"]={n:[round(P[n]['entradas']['Gmin']*100)] for n in nomes}
    return e
def cb(nomes):
    e=copy.deepcopy(base); e.update(tipo="tubulao_com_base",tipo_fundacao="TB")
    e["solos"]=[solo(n,NOMES.index(n)) for n in nomes]
    e["geometrias"]={n:{"profundidade_tensao_admissivel":"total","diametro_m":P[n]['entradas']['D'],"diametro_base_m":P[n]['entradas']['Db'],
                        "comprimento_enterrado_m":P[n]['entradas']['Lent_cb'],"altura_rodape_m":P[n]['entradas']['Lb'],"angulo_base_graus":60,
                        "afloramento_min_m":P[n]['entradas']['Gmin'],"afloramento_max_m":P[n]['entradas']['Gmax']} for n in nomes}
    e["afloramentos_cm"]={n:[round(P[n]['entradas']['Gmin']*100)] for n in nomes}
    return e
for nome,fn in (("sem_base",sb),("com_base",cb)):
    json.dump(fn(NOMES),open(D+f"entrada_rxxg_{nome}_T-I_a_V.json","w",encoding='utf-8'),indent=1,ensure_ascii=False)
    for n in NOMES:
        json.dump(fn([n]),open(D+f"entrada_rxxg_{nome}_T-{n}.json","w",encoding='utf-8'),indent=1,ensure_ascii=False)
print("ok")
