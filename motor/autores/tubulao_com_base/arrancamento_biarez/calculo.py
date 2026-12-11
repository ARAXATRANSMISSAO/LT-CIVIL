# Motor de autor (cada autor um código). Na página, este arquivo é juntado ao motor do tipo de fundação antes dele;
# rodando em Python, o motor o carrega com exec. Para validar: python -X utf8 motor/autores/tubulao_com_base/arrancamento_biarez/validar.py
# Tubulão com base · arrancamento · Biarez (Grenoble)
import math


def calc_tcb_arrancamento_biarez(pacote):
    # Modelo TB: resistência da base (B143), fuste (B152) e peso (B82).
    solo, g, materiais, cargas_tracao = obj(pacote["solo"]), obj(pacote["geometria"]), obj(pacote["materiais"]), obj(pacote["cargas_tracao"])
    p=math.radians(solo.phi_graus); t=math.tan(p)
    razao=g.diametro_m/g.diametro_base_m
    z=(g.altura_rodape_m+g.altura_alargamento_m)/2
    raio=(g.diametro_base_m-g.diametro_m)/2
    fator_base=arred_excel(.75 if z>=raio else 1-math.asin(z/raio)/(2*math.pi),4)
    coef_base=arred_excel(12*math.pi/(1+6*t*(math.pi/4-2/math.pi)+2*razao*(1+6/math.pi*t))
                          -1.6*(1-1.9*razao+.9*razao**2),4)
    le=g.comprimento_equivalente_m
    qb=arred_excel((g.area_base_m2-g.area_m2)*fator_base*coef_base*(solo.gamma_kgf_m3*le*t+solo.coesao_kgf_m2),1)
    dr=arred_excel(le/(g.diametro_m/2),3)
    alfa=arred_excel(-solo.phi_graus/8,2)
    m=arred_excel(-45+solo.phi_graus/2+alfa,2)
    a=math.radians(alfa)
    aux=math.cos(math.asin(math.sin(p)*math.sin(math.radians(m))))
    fh=arred_excel(math.tan(math.pi/4+p/2)*(aux-math.sin(p)*math.cos(math.radians(m)))/(aux+math.sin(p)*math.cos(math.radians(m))),4)
    mc=arred_excel((-math.tan(a)/t+fh*math.cos(p)*(1+math.tan(a)/t))*(1-math.tan(a)/2*dr),4)
    mg=arred_excel(math.sin(p)*math.cos(p+2*a)/(2*math.cos(a)**2)*(1-math.tan(a)/3*dr),4)
    # B145:F145 = 0. Não há termo de sobrecarga nesta adaptação.
    qf=arred_excel(math.pi*g.diametro_m*le*(solo.coesao_kgf_m2*mc+solo.gamma_kgf_m3*le*mg),1)
    # TB B154:F154 usa peso integral, inclusive no solo V; não herdar redução da versão T.
    pp=pacote['pesos']['peso_proprio_min_kgf']
    qr=arred_excel(qb+qf+pp,1)
    td=arred_excel(materiais.coef_geotecnico*max(c.vertical_kgf for c in cargas_tracao),1)
    detalhe = dict(phi_graus=solo.phi_graus, D_m=g.diametro_m, Db_m=g.diametro_base_m, c_kgf_m2=solo.coesao_kgf_m2, gamma_kgf_m3=solo.gamma_kgf_m3,
                   razao_D_Db=razao, z_m=z, raio_m=raio, fator_base=fator_base, coef_base=coef_base, Le_m=le, area_base_m2=g.area_base_m2, area_m2=g.area_m2,
                   Qbase_kgf=qb, D_sobre_R=dr, alfa_graus=alfa, m_graus=m, f_sobre_h=fh, Mc=mc, Mphi_gamma=mg, Qfuste_kgf=qf, Pp_min_kgf=pp, Qr_kgf=qr,
                   T_max_kgf=max(c.vertical_kgf for c in cargas_tracao), gamma_f=materiais.coef_geotecnico, Td_kgf=td)
    fs = arred_excel(qr/td,2)
    campos = dict(detalhe_arrancamento=detalhe, tracao_solicitante_kgf=td, resistencia_arrancamento_kgf=qr,
                  resistencia_base_kgf=qb, resistencia_fuste_kgf=qf, peso_proprio_min_kgf=pp,
                  fs_arrancamento=fs, arrancamento="ATENDE" if qr>=td else "REVER")
    atende = "ATENDE" if campos["arrancamento"] == "ATENDE" else "NÃO ATENDE"
    return {"fs": fs, "atende": atende, "hipotese": "Biarez (Grenoble)", "hipoteses": [{"nome": "Biarez (Grenoble)", "fs": fs, "atende": atende}],
            "detalhe": detalhe, "passos": ["Qr = Qbase + Qfuste + Pp,min", "Qbase: modelo de Grenoble para a base alargada", "Qfuste: atrito ao longo do comprimento equivalente",
                                            "FS = Qr / (γf · T)"], "campos": campos}


registrar({"id": "tcb.arrancamento.biarez", "esforco": "arrancamento", "tipos": ["tubulao_com_base"], "nome": "Biarez (Grenoble)",
           "fonte": "Planilha de referência do tubulão", "situacao": "validado (planilha)", "padrao": True,
           "relatorio": True, "ordem": 10, "precisa": []}, calc_tcb_arrancamento_biarez)
