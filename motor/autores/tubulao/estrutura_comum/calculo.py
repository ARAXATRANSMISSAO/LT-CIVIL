# Helpers comuns da estrutura dos tubulões com e sem base (N1 e N2): recortados sem alteração de motor/tubulao_sem_base.py.
# Na página, este arquivo é juntado ao motor antes dele; rodando em Python, o motor o carrega com exec. Não registra autor.
import math
import numpy as np


def interpolar_abaco(nu: float, mu: float, tabela: dict) -> float:
    # Interpolação bilinear usada nas planilhas dos ábacos 5.2 e 5.4.
    us = np.asarray(tabela["u"], dtype=float)
    ms = np.asarray(tabela["m"], dtype=float)
    z = np.asarray(tabela["omega"], dtype=float)
    if not (us.min() <= nu <= us.max() and ms.min() <= mu <= ms.max()):
        raise ValueError(f"Ponto fora do ábaco: ν={nu:.5f}, μ={mu:.5f}")

    iu = np.searchsorted(us, nu, side="right")
    im = np.searchsorted(ms, mu, side="right")
    u0i, u1i = max(0, iu - 1), min(len(us) - 1, iu)
    m0i, m1i = max(0, im - 1), min(len(ms) - 1, im)
    u0, u1, m0, m1 = us[u0i], us[u1i], ms[m0i], ms[m1i]

    if u0 == u1 and m0 == m1:
        return float(z[u0i, m0i])
    if u0 == u1:
        return float(np.interp(mu, [m0, m1], [z[u0i, m0i], z[u0i, m1i]]))
    if m0 == m1:
        return float(np.interp(nu, [u0, u1], [z[u0i, m0i], z[u1i, m0i]]))

    z_u0 = z[u0i, m0i] + (z[u0i, m1i] - z[u0i, m0i]) * (mu - m0) / (m1 - m0)
    z_u1 = z[u1i, m0i] + (z[u1i, m1i] - z[u1i, m0i]) * (mu - m0) / (m1 - m0)
    return float(z_u0 + (z_u1 - z_u0) * (nu - u0) / (u1 - u0))


def momento_no_fuste(carga, solo, geometria, materiais, kp, excentricidade_vertical_mm, excentricidade_horizontal_mm):
    h = carga.horizontal_kgf
    braco = geometria.afloramento_max_m + excentricidade_horizontal_mm / 1000 + 0.545 * math.sqrt(h / (solo.gamma_kgf_m3 * geometria.diametro_m * kp))
    return arred_excel(materiais.coef_estrutural * h * braco - materiais.coef_estrutural * carga.vertical_kgf * excentricidade_vertical_mm / 1000, 0)


def selecionar_bitola_longitudinal(as_requerida_cm2, geometria, materiais, armaduras, bitola_estribo_mm):
    alternativas = []

    for bitola_mm in sorted(armaduras.bitolas_longitudinais_disponiveis_mm):
        phi_cm = bitola_mm / 10
        area_barra_cm2 = math.pi * phi_cm ** 2 / 4
        perimetro_util_cm = math.pi * (
            geometria.diametro_m * 100
            - 2 * materiais.cobrimento_cm
            - phi_cm
            - 2 * bitola_estribo_mm / 10
        )

        n_por_area = int(arred_cima_excel(as_requerida_cm2 / area_barra_cm2, 0))
        # Acrescenta barras, quando necessário, para tentar atingir até 12 cm.
        n_para_faixa_ideal = math.ceil(
            perimetro_util_cm / armaduras.espacamento_longitudinal_ideal_max_cm
        )
        # NBR 6118, 18.4.2.2: no mínimo 6 barras em seção circular.
        n_barras = max(n_por_area, n_para_faixa_ideal, 6)
        espacamento_cm = arred_excel(perimetro_util_cm / n_barras, 1)
        as_adotada_cm2 = arred_excel(area_barra_cm2 * n_barras, 2)

        if armaduras.espacamento_longitudinal_ideal_min_cm <= espacamento_cm <= armaduras.espacamento_longitudinal_ideal_max_cm:
            faixa = "IDEAL"
            prioridade = 0
            distancia_ideal = abs(espacamento_cm - 11.0)
        elif armaduras.espacamento_longitudinal_min_cm <= espacamento_cm <= armaduras.espacamento_longitudinal_max_cm:
            faixa = "ACEITÁVEL"
            prioridade = 1
            distancia_ideal = min(
                abs(espacamento_cm - armaduras.espacamento_longitudinal_ideal_min_cm),
                abs(espacamento_cm - armaduras.espacamento_longitudinal_ideal_max_cm),
            )
        else:
            faixa = "REVER"
            prioridade = 2
            distancia_ideal = min(
                abs(espacamento_cm - armaduras.espacamento_longitudinal_min_cm),
                abs(espacamento_cm - armaduras.espacamento_longitudinal_max_cm),
            )

        alternativas.append({
            "bitola_mm": bitola_mm,
            "area_barra_cm2": area_barra_cm2,
            "n_por_area": n_por_area,
            "n_barras": n_barras,
            "as_adotada_cm2": as_adotada_cm2,
            "espacamento_cm": espacamento_cm,
            "faixa": faixa,
            "prioridade": prioridade,
            "distancia_ideal": distancia_ideal,
            "excesso_aco_cm2": as_adotada_cm2 - as_requerida_cm2,
        })

    if not alternativas:
        raise ValueError("Informe ao menos uma bitola longitudinal disponível.")

    escolhida = min(
        alternativas,
        key=lambda item: (
            item["prioridade"],
            item["excesso_aco_cm2"],
            item["distancia_ideal"],
            item["bitola_mm"],
        ),
    )
    return escolhida, alternativas



# =====================================================================
# ENVOLTÓRIA RESISTENTE N × M (ELU) — substitui a leitura do ábaco
# Seção de concreto + barras discretas, por compatibilidade de
# deformações (ABNT NBR 6118:2023, itens 8.2.10.1, 8.3.6 e 17.2.2):
#   - concreto: diagrama parábola-retângulo, sem resistência à tração;
#   - aço: elastoplástico perfeito (Es = 210 GPa), εsu = 10 ‰;
#   - estados-limite últimos pelos polos A (ε aço = 10 ‰), B (εcu) e C (εc2).
# Convenção: compressão positiva; tensões em kgf/cm², forças em kgf,
# comprimentos em cm e momentos em kgf·cm dentro deste bloco.
# =====================================================================
ES_KGF_CM2 = 2100000.0
EPS_SU = 0.010


def parametros_concreto(fck_mpa):
    # NBR 6118:2023, 8.2.10.1 — εc2, εcu e expoente n (fck em MPa).
    if fck_mpa <= 50:
        return 0.002, 0.0035, 2.0
    k = (90 - fck_mpa) / 100
    return 0.002 + 0.000085 * (fck_mpa - 50) ** 0.53, 0.0026 + 0.035 * k ** 4, 1.4 + 23.4 * k ** 4


def secao_circular(diametro_cm, n_faixas=240):
    # Faixas horizontais: ordenada do centro (cm) e área (cm²).
    r = diametro_cm / 2
    bordas = np.linspace(-r, r, n_faixas + 1)
    y = (bordas[:-1] + bordas[1:]) / 2
    area = 2 * np.sqrt(np.maximum(r * r - y * y, 0.0)) * np.diff(bordas)
    return y, area


def secao_quadrada(lado_cm, diagonal=False, n_faixas=240):
    # Flexão em torno do eixo principal (diagonal=False) ou da diagonal.
    if not diagonal:
        bordas = np.linspace(-lado_cm / 2, lado_cm / 2, n_faixas + 1)
        y = (bordas[:-1] + bordas[1:]) / 2
        return y, np.full_like(y, lado_cm * lado_cm / n_faixas)
    c = lado_cm / math.sqrt(2)
    bordas = np.linspace(-c, c, n_faixas + 1)
    y = (bordas[:-1] + bordas[1:]) / 2
    return y, 2 * (c - np.abs(y)) * np.diff(bordas)


def barras_circulares(n, raio_cm, giro=0.0):
    # Ordenadas das n barras distribuídas no círculo de raio raio_cm.
    ang = giro + 2 * math.pi * np.arange(n) / n
    return raio_cm * np.sin(ang)


def barras_quadradas(n, lado_util_cm, diagonal=False):
    # n múltiplo de 4, cantos incluídos, espaçamento igual no perímetro.
    c = lado_util_cm
    k = 4 * np.arange(n)
    lado, t = k // n, (k % n) / n * c  # inteiros: evita barra de canto no lado errado
    x = np.select([lado == 0, lado == 1, lado == 2], [-c / 2 + t, c / 2 + 0 * t, c / 2 - t], -c / 2 + 0 * t)
    y = np.select([lado == 0, lado == 1, lado == 2], [-c / 2 + 0 * t, -c / 2 + t, c / 2 + 0 * t], c / 2 - t)
    return (x + y) / math.sqrt(2) if diagonal else y


def caminho_ultimo(t, h, d, ec2, ecu):
    # Deformação na fibra mais comprimida e curvatura ao longo do contorno
    # último: t 0→1 polo A (aço a 10 ‰), 1→2 polo B (εcu), 2→3 polo C (εc2).
    e_topo = np.empty_like(t)
    curv = np.empty_like(t)
    a = t <= 1
    e_topo[a] = -EPS_SU + t[a] * (ecu + EPS_SU)
    curv[a] = (e_topo[a] + EPS_SU) / d
    b = (t > 1) & (t <= 2)
    xa = ecu / (ecu + EPS_SU) * d
    x = xa + (t[b] - 1) * (h - xa)
    e_topo[b] = ecu
    curv[b] = ecu / x
    c = t > 2
    e_base = (t[c] - 2) * ec2
    hc = (1 - ec2 / ecu) * h
    curv[c] = (ec2 - e_base) / (h - hc)
    e_topo[c] = ec2 + curv[c] * hc
    return e_topo, curv


class Envoltoria:
    # Pré-calcula, ao longo do contorno último (t de 0 a 3), as parcelas
    # do concreto (Nc, Mc) e as do aço por cm² de armadura (ns, ms).
    # Assim, para qualquer As: N(t) = Nc + As·ns e M(t) = Mc + As·ms.
    def __init__(self, y_conc, a_conc, y_barras, sigma_cd, fyd, fck_mpa, n_pontos=900):
        ec2, ecu, nexp = parametros_concreto(fck_mpa)
        passo = float(y_conc[1] - y_conc[0])
        ymax_c, ymin_c = float(np.max(y_conc)) + passo / 2, float(np.min(y_conc)) - passo / 2
        h = ymax_c - ymin_c
        d = ymax_c - float(np.min(y_barras))
        t = np.linspace(0.0, 3.0, n_pontos)
        e_topo, curv = caminho_ultimo(t, h, d, ec2, ecu)
        self.t, self.e_topo, self.curv, self.ymax = t, e_topo, curv, ymax_c
        eps_c = e_topo[:, None] - curv[:, None] * (ymax_c - y_conc[None, :])
        ec = np.clip(eps_c, 0.0, ec2)
        sig_c = np.where(eps_c > 0, sigma_cd * (1 - (1 - ec / ec2) ** nexp), 0.0)
        self.Nc = sig_c @ a_conc
        self.Mc = sig_c @ (a_conc * y_conc)
        eps_s = e_topo[:, None] - curv[:, None] * (ymax_c - y_barras[None, :])
        sig_s = np.clip(ES_KGF_CM2 * eps_s, -fyd, fyd)
        nb = len(y_barras)
        self.ns = sig_s.sum(axis=1) / nb
        self.ms = (sig_s @ y_barras) / nb

    def curva(self, As):
        return self.Nc + As * self.ns, self.Mc + As * self.ms

    def momento_resistente(self, Nd, As):
        # MRd (kgf·cm) para o esforço normal Nd (kgf); -inf se Nd fora da envoltória.
        N, M = self.curva(As)
        if not (N[0] <= Nd <= N[-1]):
            return -math.inf
        i = int(np.searchsorted(N, Nd))
        i = min(max(i, 1), len(N) - 1)
        n0, n1 = N[i - 1], N[i]
        f = 0.0 if n1 == n0 else (Nd - n0) / (n1 - n0)
        return float(M[i - 1] + f * (M[i] - M[i - 1]))

    def as_necessaria(self, Nd, Md, as_max):
        # Menor As (cm²) com (Nd, |Md|) dentro da envoltória; None se > as_max.
        Md = abs(Md)
        if self.momento_resistente(Nd, 0.0) >= Md:
            return 0.0
        if self.momento_resistente(Nd, as_max) < Md:
            return None
        lo, hi = 0.0, as_max
        for _ in range(60):
            m = (lo + hi) / 2
            if self.momento_resistente(Nd, m) >= Md:
                hi = m
            else:
                lo = m
        return hi


def envoltoria_pontos(env, As, n=60):
    # Pontos (Nd kgf, Md kgf·m) do ramo positivo da envoltória, para gráfico/relatório.
    N, M = env.curva(As)
    idx = np.unique(np.linspace(0, len(N) - 1, n).astype(int))
    return [[float(N[i]), float(M[i]) / 100] for i in idx]

# ---------------------------------------------------------------------
# Flexão oblíqua: contorno resistente Mx × My para um Nd fixo.
# A linha neutra gira em torno da seção; para cada inclinação acha-se, no
# contorno último, o estado com N = Nd e calculam-se Mx = Σσ·y·A e
# My = Σσ·x·A (kgf·m). Seção discretizada em fibras (x, y, área).
# ---------------------------------------------------------------------
def fibras_circulo(diametro_cm, n=44):
    r = diametro_cm / 2
    passo = diametro_cm / n
    g = -r + passo * (np.arange(n) + 0.5)
    x, y = np.meshgrid(g, g)
    dentro = x ** 2 + y ** 2 <= r * r
    x, y = x[dentro], y[dentro]
    a = np.full(x.shape, math.pi * r * r / len(x))  # área total exata
    ang = np.linspace(0, 2 * math.pi, 181)
    return (x, y, a), (r * np.cos(ang), r * np.sin(ang))


def fibras_quadrado(lado_cm, n=40):
    passo = lado_cm / n
    g = -lado_cm / 2 + passo * (np.arange(n) + 0.5)
    x, y = np.meshgrid(g, g)
    c = lado_cm / 2
    return (x.ravel(), y.ravel(), np.full(n * n, passo * passo)), (np.array([-c, c, c, -c]), np.array([-c, -c, c, c]))


def barras_circulares_xy(n, raio_cm):
    ang = 2 * math.pi * np.arange(n) / n
    return raio_cm * np.cos(ang), raio_cm * np.sin(ang)


def barras_quadradas_xy(n, lado_util_cm):
    c = lado_util_cm
    k = 4 * np.arange(n)
    lado, t = k // n, (k % n) / n * c
    x = np.select([lado == 0, lado == 1, lado == 2], [-c / 2 + t, c / 2 + 0 * t, c / 2 - t], -c / 2 + 0 * t)
    y = np.select([lado == 0, lado == 1, lado == 2], [-c / 2 + 0 * t, -c / 2 + t, c / 2 + 0 * t], c / 2 - t)
    return x, y


def contorno_mxmy(fibras, borda, barras, area_barra_cm2, lista_nd, sigma_cd, fyd, fck_mpa, n_ang=40, n_t=260):
    # Devolve, para cada Nd (kgf) da lista, os pontos [Mx, My] (kgf·m) do
    # contorno resistente; None se o Nd estiver fora da capacidade da seção.
    xc, yc, ac = fibras
    bx, by = borda
    xs, ys = barras
    ec2, ecu, nexp = parametros_concreto(fck_mpa)
    t = np.linspace(0.0, 3.0, n_t)
    saida = [[] for _ in lista_nd]
    for alfa in np.linspace(0, 2 * math.pi, n_ang, endpoint=False):
        s, c = math.sin(alfa), math.cos(alfa)
        v_c, v_b, v_s = xc * s + yc * c, bx * s + by * c, xs * s + ys * c
        vmax = float(v_b.max())
        h = vmax - float(v_b.min())
        d = vmax - float(v_s.min())
        e_topo, curv = caminho_ultimo(t, h, d, ec2, ecu)
        eps_c = e_topo[:, None] - curv[:, None] * (vmax - v_c[None, :])
        ec = np.clip(eps_c, 0.0, ec2)
        sig_c = np.where(eps_c > 0, sigma_cd * (1 - (1 - ec / ec2) ** nexp), 0.0) * ac[None, :]
        sig_s = np.clip(ES_KGF_CM2 * (e_topo[:, None] - curv[:, None] * (vmax - v_s[None, :])), -fyd, fyd) * area_barra_cm2
        N = sig_c.sum(axis=1) + sig_s.sum(axis=1)
        Mx = (sig_c @ yc + sig_s @ ys) / 100
        My = (sig_c @ xc + sig_s @ xs) / 100
        for k, nd in enumerate(lista_nd):
            if saida[k] is None or not (N[0] <= nd <= N[-1]):
                saida[k] = None
                continue
            i = min(max(int(np.searchsorted(N, nd)), 1), len(N) - 1)
            f = 0.0 if N[i] == N[i - 1] else (nd - N[i - 1]) / (N[i] - N[i - 1])
            saida[k].append([float(Mx[i - 1] + f * (Mx[i] - Mx[i - 1])), float(My[i - 1] + f * (My[i] - My[i - 1]))])
    return saida



def alfa_c(fck_mpa):
    # NBR 6118:2023, 17.2.2 — fator do bloco de tensões (0,85 até C50).
    return 0.85 if fck_mpa <= 50 else 0.85 * (1 - (fck_mpa - 50) / 200)


def _casos_n1(solo, geometria, materiais, fatores, cargas_compressao, cargas_tracao, excentricidade_vertical_mm, excentricidade_horizontal_mm):
    # Esforços de cálculo de todas as hipóteses: Nd > 0 compressão, Nd < 0 tração.
    # Na compressão aplica M1d,mín (NBR 6118, 11.3.3.4.3) e o efeito local de
    # 2ª ordem pelo pilar-padrão com curvatura aproximada (15.8.3.3.2), com o
    # fuste tratado como balanço engastado na profundidade do momento máximo.
    d_m = geometria.diametro_m
    area_cm2 = math.pi * (d_m * 100) ** 2 / 4
    casos = []
    for tipo, sinal, cargas in (("compressão", 1, cargas_compressao), ("tração", -1, cargas_tracao)):
        for carga in cargas:
            nd = arred_excel(carga.vertical_kgf * materiais.coef_estrutural, 0)
            md = momento_no_fuste(carga, solo, geometria, materiais, fatores["Kp"], excentricidade_vertical_mm, excentricidade_horizontal_mm)
            c = {"tipo": tipo, "hipotese": carga.hipotese, "nd": nd, "Nd": sinal * nd, "md": md, "md1": md,
                 "ht": abs(carga.transversal_kgf), "hl": abs(carga.longitudinal_kgf),
                 "m1d_min": 0.0, "lambda": 0.0, "lambda_lim": 0.0, "m2d": 0.0, "m1d_min_2a": 0.0,
                 # momento no topo do fuste (sem o braço da carga horizontal)
                 "m_topo": materiais.coef_estrutural * (carga.horizontal_kgf * excentricidade_horizontal_mm - carga.vertical_kgf * excentricidade_vertical_mm) / 1000}
            if tipo == "compressão" and nd > 0:
                m1 = max(abs(md), nd * (0.015 + 0.03 * d_m))
                h = carga.horizontal_kgf
                ell = geometria.afloramento_max_m + (0.545 * math.sqrt(h / (solo.gamma_kgf_m3 * d_m * fatores["Kp"])) if h > 0 else 0.0)
                le = 2 * ell
                lam = le / (d_m / 4)
                lam_lim = min(90.0, max(35.0, (25 + 12.5 * (m1 / nd) / d_m) / 0.9))  # αb = 0,90 (balanço)
                if lam > 90:
                    raise ValueError(f"Hipótese {carga.hipotese}: esbeltez do fuste λ = {lam:.1f} > 90 — método de 2ª ordem não habilitado.")
                m2 = 0.0
                md_tot = m1
                nu_nbr = nd / (area_cm2 * materiais.fcd_mpa * 10)
                curvatura = min(0.005 / (d_m * (nu_nbr + 0.5)), 0.005 / d_m)
                m2_curv = nd * le ** 2 / 10 * curvatura
                if lam > lam_lim:
                    m2 = m2_curv
                    md_tot = max(m1, 0.9 * m1 + m2)
                # Envoltória mínima com 2ª ordem (15.3.2): M1d,mín + M2d, com αb = 1,0
                # e λ1 calculado com a excentricidade mínima de 1ª ordem.
                m1d_min = nd * (0.015 + 0.03 * d_m)
                lam_lim_min = min(90.0, max(35.0, 25 + 12.5 * (0.015 + 0.03 * d_m) / d_m))
                c.update(md=md_tot, m1d_min=m1d_min, m1d_min_2a=m1d_min + (m2_curv if lam > lam_lim_min else 0.0),
                         **{"lambda": lam, "lambda_lim": lam_lim, "m2d": m2, "lambda_lim_min": lam_lim_min})
            casos.append(c)
    return casos


def _raio_barras_cm(geometria, materiais, bitola_mm, bitola_estribo_mm):
    return geometria.diametro_m * 100 / 2 - materiais.cobrimento_cm - bitola_estribo_mm / 10 - bitola_mm / 20


def _verificar_barras(env_args, casos, n_barras, raio_cm, area_barra_cm2):
    # MRd (kgf·m) e Md/MRd de todas as hipóteses com as barras reais, na pior
    # posição do arranjo (barra no eixo de flexão ou entre duas barras).
    y_conc, a_conc, sigma_cd, fyd, fck_mpa = env_args
    As = n_barras * area_barra_cm2
    envs = [Envoltoria(y_conc, a_conc, barras_circulares(n_barras, raio_cm, g), sigma_cd, fyd, fck_mpa)
            for g in (0.0, math.pi / n_barras)]
    linhas = []
    for c in casos:
        mrd = min(e.momento_resistente(c["Nd"], As) for e in envs) / 100
        linhas.append({"MRd_kgfm": mrd, "utilizacao": math.inf if mrd <= 0 else abs(c["md"]) / mrd})
    i_pior = max(range(len(casos)), key=lambda i: linhas[i]["utilizacao"])
    env_pior = min(envs, key=lambda e: e.momento_resistente(casos[i_pior]["Nd"], As))
    return linhas, i_pior, env_pior, envs


def _alternativas_n1(env_args, casos, contornos, geometria, materiais, armaduras, bitola_estribo_mm, as_requerida, escolhida):
    # Para a troca de bitola na interface: com cada bitola disponível, o número de
    # barras sai da mesma As requerida (mín. 6) e as barras são verificadas de novo.
    saida = {}
    for b in sorted(armaduras.bitolas_longitudinais_disponiveis_mm):
        ab = math.pi * (b / 10) ** 2 / 4
        n = escolhida["n_barras"] if b == escolhida["bitola_mm"] else max(math.ceil(as_requerida / ab - 1e-9), 6)
        raio = _raio_barras_cm(geometria, materiais, b, bitola_estribo_mm)
        linhas, ip, env, envs = _verificar_barras(env_args, casos, n, raio, ab)
        As = n * ab
        ang = np.linspace(0, 2 * math.pi, 41)
        circ = []
        for c in contornos:
            # seção circular: o contorno Mx × My é um círculo de raio MRd(Nd)
            r = min(e.momento_resistente(c["Nd_kgf"], As) for e in envs) / 100
            circ.append([[float(r * math.cos(t)), float(r * math.sin(t))] for t in ang[:-1]] if r > 0 else None)
        saida[f"{b:g}"] = {
            "n_barras": n, "MRd_n1_kgfm": linhas[ip]["MRd_kgfm"], "utilizacao_n1": linhas[ip]["utilizacao"],
            "hipotese_verificacao_n1": f"{casos[ip]['tipo']} {casos[ip]['hipotese']}",
            "casos": linhas, "envoltoria_n1": envoltoria_pontos(env, As), "contornos": circ,
        }
    return saida


def _componentes_mxmy(md, ht, hl, tipo="compressão", lancamento: str = "eixo"):
    if lancamento == "eixo":
        # compressão em +Mx e tração em −Mx, para os pontos não se sobreporem
        return (abs(md) if tipo == "compressão" else -abs(md)), 0.0
    h = math.hypot(ht, hl)
    return (abs(md), 0.0) if h == 0 else (abs(md) * ht / h, abs(md) * hl / h)


def _mxmy_tubulao(casos, as_casos, geometria, n_barras, raio, area_barra_cm2, sigma_cd, fyd, fck_mpa, lancamento: str = "eixo"):
    # Plano Mx × My: contornos resistentes das barras adotadas no Nd da hipótese
    # crítica de compressão e de tração, elipse de M1d,mín e pontos solicitantes.
    d_m = geometria.diametro_m
    grupos = {}
    for c, a in zip(casos, as_casos):
        if c["tipo"] not in grupos or a > grupos[c["tipo"]][1]:
            grupos[c["tipo"]] = (c, a)
    tipos = list(grupos)
    fib, borda = fibras_circulo(d_m * 100)
    contornos = contorno_mxmy(fib, borda, barras_circulares_xy(n_barras, raio), area_barra_cm2,
                              [grupos[t][0]["Nd"] for t in tipos], sigma_cd, fyd, fck_mpa)
    saida = {"casos": [], "contornos": []}
    for t, pts in zip(tipos, contornos):
        c = grupos[t][0]
        item = {"tipo": t, "hipotese": c["hipotese"], "Nd_kgf": c["Nd"], "pontos": pts, "secoes": []}
        # Seções do fuste: topo, intermediária (média linear) e base = seção crítica
        # (profundidade do momento máximo), esta já com a 2ª ordem quando houver.
        # diagrama linear de 1ª ordem entre topo (−V·e_v + H·e_h) e base: média com sinal
        for nome, m in (("topo", abs(c["m_topo"])), ("intermediária", abs(c["m_topo"] + c["md1"]) / 2), ("base", abs(c["md"]))):
            mx, my = _componentes_mxmy(m, c["ht"], c["hl"], t, lancamento)
            item["secoes"].append({"secao": nome, "M_kgfm": m, "Mx_kgfm": mx, "My_kgfm": my})
        if t == "compressão":
            item["m1d_min_xx"] = item["m1d_min_yy"] = c["m1d_min"]
            item["m1d_min_2a_xx"] = item["m1d_min_2a_yy"] = c["m1d_min_2a"]
        saida["contornos"].append(item)
    for c in casos:
        mx, my = _componentes_mxmy(c["md"], c["ht"], c["hl"], c["tipo"], lancamento)
        saida["casos"].append({"tipo": c["tipo"], "hipotese": c["hipotese"], "Nd_kgf": c["Nd"], "Mx_kgfm": mx, "My_kgfm": my})
    return saida


def _arredondar_transpasse(transpasse_calculado, fator_momento):
    # Adota sempre o próximo múltiplo de 5 cm, sem reduzir o valor calculado.
    return math.ceil(round(transpasse_calculado / 5, 10)) * 5


# Ábacos da planilha (ω por ν e μ): usados pelo autor do ábaco e como referência na envoltória.
ABACO_52 = {"u":[0,0.01,0.02,0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.1,0.11,0.12,0.13,0.14,0.15,0.16,0.17,0.18,0.19,0.2,0.21,0.22,0.23,0.24,0.25],"m":[0,0.01,0.02,0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.1,0.11,0.12,0.13,0.14,0.15],"omega":[[0,0.04,0.07,0.1,0.12,0.17,0.2,0.25,0.29,0.34,0.39,0.42,0.48,0.51,0.56,0.61],[0.01,0.05,0.08,0.11,0.14,0.18,0.21,0.26,0.3,0.35,0.4,0.43,0.49,0.52,0.57,0.620000000000002],[0.02,0.06,0.09,0.12,0.15,0.19,0.23,0.27,0.31,0.36,0.41,0.44,0.5,0.53,0.58,0.630000000000002],[0.04,0.07,0.1,0.13,0.16,0.2,0.24,0.28,0.33,0.37,0.42,0.45,0.51,0.54,0.59,0.640000000000002],[0.06,0.08,0.11,0.14,0.17,0.22,0.25,0.29,0.34,0.38,0.43,0.46,0.52,0.55,0.6,0.650000000000002],[0.07,0.09,0.12,0.15,0.19,0.23,0.26,0.3,0.35,0.39,0.44,0.47,0.53,0.56,0.61,0.660000000000002],[0.08,0.1,0.13,0.16,0.2,0.24,0.27,0.31,0.36,0.4,0.45,0.48,0.54,0.57,0.62,0.670000000000001],[0.09,0.11,0.14,0.17,0.21,0.25,0.28,0.32,0.37,0.41,0.46,0.49,0.55,0.58,0.63,0.680000000000001],[0.1,0.12,0.16,0.18,0.23,0.26,0.29,0.33,0.38,0.42,0.47,0.5,0.56,0.59,0.64,0.690000000000001],[0.11,0.13,0.18,0.2,0.24,0.27,0.3,0.35,0.39,0.43,0.48,0.51,0.57,0.6,0.65,0.700000000000001],[0.12,0.15,0.19,0.21,0.25,0.28,0.31,0.36,0.4,0.44,0.49,0.52,0.58,0.61,0.66,0.710000000000001],[0.13,0.16,0.2,0.22,0.26,0.29,0.32,0.37,0.41,0.45,0.5,0.53,0.59,0.62,0.67,0.720000000000001],[0.14,0.17,0.21,0.23,0.27,0.31,0.33,0.38,0.42,0.46,0.51,0.54,0.6,0.63,0.68,0.730000000000001],[0.15,0.18,0.22,0.24,0.28,0.32,0.35,0.39,0.43,0.47,0.52,0.55,0.61,0.64,0.69,0.740000000000001],[0.17,0.19,0.23,0.26,0.29,0.33,0.36,0.4,0.44,0.48,0.53,0.56,0.62,0.65,0.7,0.750000000000001],[0.18,0.21,0.24,0.27,0.3,0.34,0.38,0.41,0.45,0.5,0.54,0.57,0.63,0.66,0.71,0.760000000000001],[0.2,0.22,0.25,0.28,0.31,0.35,0.39,0.42,0.46,0.51,0.55,0.58,0.64,0.67,0.72,0.77],[0.21,0.23,0.27,0.29,0.33,0.36,0.4,0.43,0.47,0.52,0.56,0.59,0.65,0.68,0.73,0.78],[0.23,0.25,0.28,0.31,0.35,0.38,0.42,0.44,0.48,0.53,0.57,0.6,0.66,0.69,0.74,0.79],[0.24,0.27,0.29,0.32,0.36,0.39,0.43,0.45,0.49,0.54,0.58,0.61,0.67,0.7,0.75,0.8],[0.26,0.28,0.3,0.33,0.37,0.4,0.44,0.47,0.5,0.55,0.59,0.62,0.68,0.71,0.77,0.81],[0.27,0.29,0.31,0.34,0.38,0.41,0.45,0.48,0.51,0.56,0.6,0.64,0.69,0.72,0.78,0.82],[0.28,0.3,0.32,0.35,0.39,0.42,0.46,0.49,0.52,0.57,0.61,0.65,0.7,0.73,0.79,0.83],[0.29,0.31,0.33,0.36,0.4,0.43,0.47,0.5,0.53,0.58,0.63,0.66,0.71,0.74,0.8,0.84],[0.3,0.32,0.34,0.37,0.41,0.44,0.48,0.51,0.55,0.59,0.64,0.67,0.72,0.76,0.81,0.85],[0.31,0.33,0.35,0.39,0.42,0.45,0.49,0.52,0.56,0.6,0.65,0.68,0.73,0.77,0.82,0.86]]}
ABACO_54 = {"u":[0,0.01,0.02,0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.1,0.11,0.12,0.13,0.14,0.15,0.16,0.17,0.18,0.19,0.2,0.21,0.22,0.23,0.24,0.25],"m":[0,0.01,0.02,0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.1,0.11,0.12,0.13,0.14,0.15],"omega":[[0,0.04,0.05,0.09,0.12,0.16,0.19,0.23,0.26,0.3,0.34,0.38,0.41,0.45,0.5,0.54],[0.01,0.05,0.06,0.1,0.13,0.17,0.2,0.24,0.27,0.31,0.35,0.39,0.42,0.46,0.51,0.55],[0.02,0.06,0.08,0.11,0.14,0.18,0.21,0.25,0.28,0.32,0.36,0.4,0.43,0.47,0.52,0.56],[0.04,0.07,0.09,0.13,0.16,0.19,0.22,0.26,0.29,0.33,0.37,0.41,0.44,0.48,0.53,0.57],[0.05,0.08,0.11,0.14,0.17,0.2,0.23,0.27,0.3,0.34,0.38,0.42,0.45,0.49,0.54,0.58],[0.06,0.09,0.12,0.15,0.18,0.21,0.24,0.28,0.31,0.35,0.39,0.43,0.46,0.5,0.55,0.59],[0.07,0.1,0.13,0.16,0.19,0.22,0.25,0.29,0.32,0.36,0.4,0.44,0.47,0.51,0.56,0.6],[0.08,0.11,0.14,0.17,0.2,0.23,0.26,0.3,0.33,0.37,0.41,0.45,0.48,0.52,0.57,0.61],[0.09,0.13,0.15,0.18,0.21,0.24,0.27,0.31,0.34,0.38,0.42,0.46,0.49,0.53,0.58,0.62],[0.11,0.15,0.16,0.19,0.22,0.25,0.28,0.32,0.35,0.39,0.43,0.47,0.5,0.54,0.59,0.63],[0.12,0.16,0.17,0.2,0.23,0.26,0.29,0.33,0.36,0.4,0.44,0.48,0.51,0.55,0.6,0.64],[0.14,0.17,0.18,0.21,0.24,0.27,0.3,0.34,0.37,0.41,0.45,0.49,0.52,0.56,0.61,0.65],[0.15,0.18,0.19,0.22,0.25,0.28,0.31,0.35,0.38,0.42,0.46,0.5,0.53,0.57,0.62,0.66],[0.17,0.19,0.2,0.23,0.26,0.3,0.32,0.36,0.39,0.43,0.47,0.51,0.54,0.58,0.63,0.67],[0.19,0.2,0.22,0.24,0.28,0.31,0.33,0.37,0.4,0.44,0.48,0.52,0.55,0.59,0.64,0.68],[0.2,0.21,0.24,0.26,0.29,0.32,0.35,0.38,0.41,0.45,0.49,0.53,0.56,0.6,0.65,0.69],[0.21,0.22,0.25,0.27,0.3,0.33,0.355,0.39,0.42,0.46,0.5,0.54,0.57,0.61,0.66,0.695],[0.22,0.23,0.26,0.28,0.31,0.34,0.36,0.4,0.43,0.47,0.51,0.55,0.58,0.62,0.67,0.7],[0.23,0.25,0.27,0.29,0.32,0.35,0.365,0.41,0.44,0.48,0.52,0.56,0.59,0.63,0.68,0.71],[0.24,0.28,0.29,0.3,0.33,0.36,0.38,0.42,0.45,0.49,0.53,0.57,0.6,0.64,0.69,0.72],[0.25,0.29,0.3,0.31,0.34,0.37,0.39,0.43,0.46,0.5,0.54,0.58,0.61,0.65,0.7,0.73],[0.27,0.3,0.32,0.33,0.35,0.38,0.4,0.44,0.47,0.51,0.55,0.59,0.62,0.66,0.71,0.74],[0.28,0.31,0.33,0.34,0.36,0.39,0.41,0.45,0.48,0.52,0.56,0.6,0.63,0.67,0.715,0.75],[0.29,0.32,0.34,0.36,0.38,0.4,0.42,0.46,0.49,0.53,0.57,0.605,0.64,0.68,0.72,0.76],[0.31,0.33,0.35,0.37,0.39,0.41,0.44,0.47,0.5,0.54,0.58,0.61,0.65,0.685,0.73,0.765],[0.32,0.34,0.36,0.39,0.41,0.43,0.46,0.48,0.52,0.55,0.59,0.62,0.66,0.69,0.74,0.77]]}
