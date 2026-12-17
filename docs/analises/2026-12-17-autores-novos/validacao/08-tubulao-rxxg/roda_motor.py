# Roda os motores do programa (autor a autor, como o maestro) com as entradas equivalentes da RXXg.
# Usa modo "pacotes" para montar o pacote de cada solo e chama cada autor isolado (um erro não derruba os outros).
import json, contextlib, io, importlib.util
M=r"C:/Users/ana.urnauer/OneDrive - ARAXA/Área de Trabalho/CLAUDE/meu-site/motor/"
D=r"C:/Users/ana.urnauer/AppData/Local/Temp/claude/s/969345571697/scratchpad/validacao/tubulao-rxxg/"
def carregar(tipo):
    spec=importlib.util.spec_from_file_location("m_"+tipo, M+tipo+".py"); mod=importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(mod)
    return mod
def tenta(fn, pac):
    try: return fn(pac)
    except Exception as ex: return {"erro": f"{type(ex).__name__}: {ex}"}
out={}
for tipo,nome,p in (("tubulao_sem_base","sem_base","tsb"),("tubulao_com_base","com_base","tcb")):
    mod=carregar(tipo); g=vars(mod)
    ent=json.load(open(D+f"entrada_rxxg_{nome}_T-I_a_V.json",encoding='utf-8'))
    # rodar completo (para registrar o que o programa faria)
    with contextlib.redirect_stdout(io.StringIO()): completo=json.loads(mod.rodar(json.dumps(ent)))
    pacs=json.loads(mod.rodar(json.dumps(dict(ent,modo="pacotes"))))
    res={}
    for s,pac in pacs.items():
        r={}
        r["compressao"]=tenta(g[f"calc_{p}_compressao_terzaghi"],pac)
        r["tomb_broms_planilha"]=tenta(g[f"calc_{p}_tombamento_broms_planilha"],pac)
        r["arrancamento"]=tenta(g[f"calc_{p}_arrancamento_biarez"],pac)
        r["estribos"]=tenta(g["calc_tub_estribos_n2"],pac)
        bit=r["estribos"].get("campos",{}).get("bitola_estribo_adotada_mm",6.3)
        pn1=dict(pac,estrutural={"bitola_estribo_mm":bit})
        with contextlib.redirect_stdout(io.StringIO()): r["n1_envoltoria"]=tenta(g["calc_tub_armadura_fuste_envoltoria"],pn1)
        with contextlib.redirect_stdout(io.StringIO()): r["n1_abaco"]=tenta(g[f"calc_{p}_armadura_fuste_abaco"],pn1)
        mu=r["n1_envoltoria"].get("campos",{}).get("MRd_n1_kgfm")
        r["tomb_broms_livro"]=tenta(g[f"calc_{p}_tombamento_broms_livro"],dict(pac,estrutural={"bitola_estribo_mm":bit,"Mu_n1_kgfm":mu}))
        r["tomb_broms_livro_sem_Mu"]=tenta(g[f"calc_{p}_tombamento_broms_livro"],dict(pac,estrutural={}))
        r["pacote_pesos"]=pac.get("pesos")
        res[s]=r
    out[tipo]={"autores":res,"erros_rodar_completo":completo["erros"],"stub":completo["stub"]}
json.dump(out,open(D+"rxxg_motor_saida.json","w",encoding='utf-8'),indent=1,ensure_ascii=False,default=str)
for t in out:
    print(t,"erros rodar():",out[t]["erros_rodar_completo"])
    for s,r in out[t]["autores"].items():
        print(" ",s,{k:(v.get("fs") if "erro" not in v else v["erro"][:70]) for k,v in r.items() if isinstance(v,dict) and k!="pacote_pesos"})
