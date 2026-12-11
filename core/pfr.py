"""BioSim V31 - modelo PFR isotermico, ejecutado realmente en Python.

Basado en la auditoria de cinetica V31 del Grupo 02. Este modulo NO ejecuta
DWSIM ni predice separacion LLE/VLE. La densidad se aproxima constante al
modificar alimentaciones; la composicion y el caudal cambian en el reactor.

Reaccion: trioleina + 3 metanol -> 3 oleato de metilo + glicerol.
Velocidad: r = k1(T) C_KOH C_TG C_MeOH.
Ecuacion de conversion: dX/dt = k1 C_KOH C_TG,0 (1-X)(theta-3X).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any

R = 8.314462618
MW = {
    "TG": 57 * 12.011 + 104 * 1.008 + 6 * 15.999,
    "MeOH": 12.011 + 4 * 1.008 + 15.999,
    "FAME": 19 * 12.011 + 36 * 1.008 + 2 * 15.999,
    "Gly": 3 * 12.011 + 8 * 1.008 + 3 * 15.999,
}
MW_KOH = 39.0983 + 15.999 + 1.008
T_EXP_C = (35.0, 45.0, 55.0, 65.0, 72.0)
K_EXP = (0.136, 0.260, 0.486, 1.108, 2.270)
T_NOM_K = 328.15
V_NOM_L = 12.91775
Q_NOM_LH = 155.01695189940676
TG_NOM_KGH = 100.0
MEOH_NOM_KGH = 32.57094018493638
DENSIDAD_NOM_KG_L = (TG_NOM_KGH + MEOH_NOM_KGH) / Q_NOM_LH
DIAMETRO_NOM_MM = 80.0
LONGITUD_NOM_M = V_NOM_L / (1000 * math.pi * (DIAMETRO_NOM_MM / 2000) ** 2)
C_KOH_NOM = (1000.0 / MW_KOH) / 155.013


def ajuste_arrhenius(excluir_55: bool = False) -> dict[str, float]:
    puntos = [(t, k) for t, k in zip(T_EXP_C, K_EXP) if not (excluir_55 and t == 55)]
    xs = [1.0 / (273.15 + t) for t, _ in puntos]
    ys = [math.log(k) for _, k in puntos]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x-mx)*(y-my) for x,y in zip(xs,ys)) / sum((x-mx)**2 for x in xs)
    intercept = my - slope * mx
    resid = sum((y-(intercept+slope*x))**2 for x,y in zip(xs,ys))
    total = sum((y-my)**2 for y in ys)
    return {"A": math.exp(intercept), "Ea_J_mol": -slope * R,
            "R2": 1.0 - resid / total,
            "k1_55": math.exp(intercept + slope / T_NOM_K)}


AJUSTE = ajuste_arrhenius()
LOOCV = ajuste_arrhenius(excluir_55=True)
# Coincidir con la parametrizacion y redondeo documentados en V31.
A_APARENTE_DWSIM = round(AJUSTE["A"] * C_KOH_NOM / 60000.0, 3)
EA_CONFIGURADA_J_MOL = 66027.57
KAPP_55 = 60000.0 * A_APARENTE_DWSIM * math.exp(-EA_CONFIGURADA_J_MOL/(R*T_NOM_K))
K1_GLOBAL_55 = KAPP_55 / C_KOH_NOM


@dataclass(frozen=True)
class Entradas:
    trioleina_kg_h: float = TG_NOM_KGH
    metanol_kg_h: float = MEOH_NOM_KGH
    temperatura_C: float = 55.0
    diametro_mm: float = DIAMETRO_NOM_MM
    longitud_m: float = LONGITUD_NOM_M
    presion_bar: float = 2.0
    densidad_kg_L: float = DENSIDAD_NOM_KG_L
    C_KOH_mol_L: float = C_KOH_NOM
    modelo: str = "arrhenius"

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "Entradas":
        if not isinstance(value, dict):
            raise ValueError("Los datos deben ser un objeto JSON.")
        permitidos = set(cls.__dataclass_fields__)
        valores = {}
        for key in permitidos:
            val = value.get(key, getattr(cls(), key))
            if key == "modelo":
                if val not in ("arrhenius", "tabulada55", "loocv"):
                    raise ValueError("Modelo cinetico no reconocido.")
                valores[key] = val
            else:
                try:
                    f = float(val)
                except (ValueError, TypeError):
                    raise ValueError(f"Dato numerico invalido: {key}.") from None
                if not math.isfinite(f):
                    raise ValueError(f"Dato no finito: {key}.")
                valores[key] = f
        result = cls(**valores)
        limites = {
            "trioleina_kg_h": (1, 2500),
            "metanol_kg_h": (0.01, 2500),
            "temperatura_C": (20, 90),
            "diametro_mm": (15, 500),
            "longitud_m": (0.05, 30),
            "presion_bar": (0.5, 30),
            "densidad_kg_L": (0.55, 1.15),
            "C_KOH_mol_L": (0.001, 0.6),
        }
        for key, (lo, hi) in limites.items():
            v = getattr(result, key)
            if not lo <= v <= hi:
                raise ValueError(f"{key}: debe estar entre {lo} y {hi}.")
        if result.modelo == "tabulada55" and abs(result.temperatura_C - 55.0) > 0.0001:
            raise ValueError("La constante tabulada k1=0,486 solo corresponde a 55 grados C. Seleccione Arrhenius para otra temperatura.")
        return result


def k1_temperatura(T_C: float, modelo: str) -> float:
    tk = T_C + 273.15
    if modelo == "arrhenius":
        return K1_GLOBAL_55 * math.exp(-EA_CONFIGURADA_J_MOL / R * (1.0/tk - 1.0/T_NOM_K))
    if modelo == "loocv":
        return LOOCV["A"] * math.exp(-LOOCV["Ea_J_mol"]/(R*tk))
    if modelo == "tabulada55" and abs(T_C - 55.0) <= 0.0001:
        return 0.486
    raise ValueError("Modelo cinetico y temperatura incompatibles.")


def x_analitica(theta: float, a: float, t: float) -> float:
    if t <= 0 or a <= 0:
        return 0.0
    if abs(theta - 3.0) < 1e-9:
        z = 3.0*a*t
        return z/(1.0+z)
    if theta > 3:
        e = math.exp(-a*(theta-3.0)*t)
        return theta*(1-e)/(theta-3.0*e)
    e = math.exp(a*(theta-3.0)*t)
    return theta*(e-1.0)/(theta*e-3.0)


def _dp45_step(func, t: float, x: float, h: float) -> tuple[float,float]:
    """Paso Dormand-Prince 5(4) para la variable escalar X."""
    k1=func(t,x)
    k2=func(t+h*(1/5),x+h*((1/5)*k1))
    k3=func(t+h*(3/10),x+h*((3/40)*k1+(9/40)*k2))
    k4=func(t+h*(4/5),x+h*((44/45)*k1-(56/15)*k2+(32/9)*k3))
    k5=func(t+h*(8/9),x+h*((19372/6561)*k1-(25360/2187)*k2+(64448/6561)*k3-(212/729)*k4))
    k6=func(t+h,x+h*((9017/3168)*k1-(355/33)*k2+(46732/5247)*k3+(49/176)*k4-(5103/18656)*k5))
    x5=x+h*((35/384)*k1+(500/1113)*k3+(125/192)*k4-(2187/6784)*k5+(11/84)*k6)
    k7=func(t+h,x5)
    x4=x+h*((5179/57600)*k1+(7571/16695)*k3+(393/640)*k4-(92097/339200)*k5+(187/2100)*k6+(1/40)*k7)
    return x5,abs(x5-x4)


def perfil_rk45(theta:float, a:float, tau:float, n:int=120)->tuple[list[float], list[float], int]:
    def f(_,x): return a*(1-x)*(theta-3*x)
    tiempos=[tau*i/n for i in range(n+1)]
    xx=[0.0]
    t,x=0.0,0.0
    h=min(tau/40.0, 0.1)
    pasos=0
    for target in tiempos[1:]:
        guard=0
        while t < target-1e-12:
            guard += 1
            if guard>10000:
                raise RuntimeError("El integrador RK45 no alcanzo el punto requerido.")
            hh=min(h,target-t)
            xnew,err=_dp45_step(f,t,x,hh)
            tol=1e-11+1e-9*max(abs(x),abs(xnew))
            if err<=tol:
                t+=hh
                x=xnew
                pasos+=1
            factor=2.5 if err==0 else 0.9*(tol/err)**0.2
            h=max(1e-7,min(tau/2,max(0.18,min(4.0,factor))*hh))
        xx.append(min(max(x,0.0),min(1.0,theta/3.0)))
    return tiempos,xx,pasos


def simular(entrada: Entradas) ->dict[str,Any]:
    p=entrada
    v_l=math.pi*(p.diametro_mm/2000.0)**2*p.longitud_m*1000.0
    f_total=p.trioleina_kg_h+p.metanol_kg_h
    q_l_h=f_total/p.densidad_kg_L
    q_l_min=q_l_h/60.0
    tau=v_l/q_l_min
    mol_tg_h=1000*p.trioleina_kg_h/MW["TG"]
    mol_meoh_h=1000*p.metanol_kg_h/MW["MeOH"]
    theta=mol_meoh_h/mol_tg_h
    c_tg0=mol_tg_h/q_l_h
    k1=k1_temperatura(p.temperatura_C,p.modelo)
    a=k1*p.C_KOH_mol_L*c_tg0
    t,conv,pasos=perfil_rk45(theta,a,tau)
    X=conv[-1]
    X_ex=x_analitica(theta,a,tau)
    consumed=mol_tg_h*X
    mol_out={"TG":mol_tg_h-consumed,"MeOH":mol_meoh_h-3*consumed,
             "FAME":3*consumed,"Gly":consumed}
    outkg={key:max(0.0,val)*MW[key]/1000 for key,val in mol_out.items()}
    balance_error=f_total-sum(outkg.values())
    if abs(balance_error) > 1e-7:
        raise ArithmeticError("El balance de masa no cierra con las masas molares.")
    profile=[{"longitud_m":round(p.longitud_m*u/tau,6) if tau else 0.0,
              "tiempo_min":round(u,6),"conversion_pct":round(xx*100,8)}
             for u,xx in zip(t,conv)]
    avisos=[]
    if not 35<=p.temperatura_C<=72:
        avisos.append("Temperatura fuera del intervalo experimental 35-72 C: extrapolacion cinetica.")
    if theta<3:
        avisos.append("Metanol subestequiometrico: el limite de conversion es theta/3.")
    if not 0.058<=p.C_KOH_mol_L<=0.173:
        avisos.append("KOH efectivo fuera del intervalo experimental usado como referencia.")
    if abs(p.presion_bar-2)>0.001:
        avisos.append("La presion se registra, pero no cambia la conversion en este PFR isotermico ideal.")
    avisos.append("Caudal volumetrico estimado con densidad aparente constante; no se efectua flash ni balance termico.")
    return {
        "entradas":asdict(p),"modelo":"PFR isotermico ideal con integrador Dormand-Prince RK45",
        "variables":{
            "volumen_L":v_l,"caudal_L_min":q_l_min,"caudal_L_h":q_l_h,
            "tiempo_espacial_min":tau,"theta_meoh_tg":theta,
            "concentracion_TG0_mol_L":c_tg0,"C_KOH_mol_L":p.C_KOH_mol_L,
            "k1_L2_mol2_min":k1,"pasos_rk45":pasos,
        },
        "resultados":{
            "conversion_pct":X*100,"conversion_analitica_pct":X_ex*100,
            "error_RK45_analitica_pp":abs(X-X_ex)*100,
            "produccion_FAME_teorica_kg_h":outkg["FAME"],
            "glicerol_generado_kg_h":outkg["Gly"],
            "balance_entrada_kg_h":f_total,"balance_salida_kg_h":sum(outkg.values()),
            "residuo_masa_kg_h":balance_error,
            "limite_conversion_pct":min(1.0,theta/3.0)*100,
            "salida_reactor_kg_h":{
                "Trioleina":outkg["TG"],"Metanol":outkg["MeOH"],
                "Oleato de metilo (FAME)":outkg["FAME"],"Glicerol":outkg["Gly"]
            }
        },
        "perfil":profile,
        "avisos":avisos,
        "alcance":"Prediccion PFR en Python. No es nueva simulacion DWSIM ni separacion comercial de biodiesel.",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(simular(Entradas()),indent=2,ensure_ascii=False))
