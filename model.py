"""Modello illustrativo omogeneo, Paper Fondo PMI, §§ 7.4–7.5.
Importi in milioni di euro; percentuali espresse come frazioni (0.8 = 80%).
Nessuna calibrazione nazionale. Flussi temporali del caso base mantenuti fissi.
"""
from dataclasses import dataclass, replace, asdict
from itertools import product
from math import isfinite

@dataclass(frozen=True)
class Params:
    L: float = 1000.0
    g: float = .80
    d: float = .05
    e: float = .60
    rho: float = .40
    alpha: float = .60
    r: float = .03
    s: float = .25
    lam: float = .15
    H: float = 0.0
    TB: int = 5
    admin: float = 1.0
    fee: float = 2.0

BASE = Params()
PRESETS = {
    'Caso base (α = 60%)': BASE,
    'Addizionalità 30%': replace(BASE, alpha=.30),
    'Addizionalità 90%': replace(BASE, alpha=.90),
    'Addizionalità 15%': replace(BASE, alpha=.15),
    'Ulteriori costi H = 5 mln': replace(BASE, H=5),
    'Stress congiunto': replace(BASE, alpha=.15, d=.20, rho=.20, H=5),
}

def annuity(r: float, n: int) -> float:
    return sum((1+r)**(-t) for t in range(1, n+1))

def calculate(p: Params) -> dict:
    if not all(isfinite(x) for x in asdict(p).values()):
        raise ValueError('Parametri non finiti.')
    for key in ('g','d','e','rho','alpha','s'):
        if not 0 <= getattr(p,key) <= 1:
            raise ValueError(f'{key} deve essere tra 0 e 1.')
    if p.L <= 0 or p.alpha <= 0 or p.s >= 1 or p.r < 0 or p.lam < 0 or p.admin < 0 or p.fee < 0:
        raise ValueError('Parametri fuori dal dominio del modello.')
    if not isinstance(p.TB, int) or p.TB < 1:
        raise ValueError('La durata dei benefici deve essere un intero positivo.')
    exposure = p.L*p.d*p.e
    payout = p.g*exposure
    recovery = payout*p.rho
    el = payout-recovery
    pv_payout = payout/(1+p.r)**3
    pv_recovery = recovery/(1+p.r)**5
    pv_admin = p.admin*annuity(p.r,5)
    cf = pv_payout-pv_recovery+pv_admin-p.fee
    K = pv_admin+p.lam*cf+p.H
    additional = p.alpha*p.L
    factor = annuity(p.r,p.TB)
    denominator = additional*(1-p.s)*factor
    threshold = K/denominator
    return dict(exposure=exposure, payout=payout, recovery=recovery, EL=el,
                pv_payout=pv_payout, pv_recovery=pv_recovery, pv_admin=pv_admin,
                CF=cf, distortion=p.lam*cf, K=K, additional=additional,
                fiscal_ratio=cf/additional, factor=factor, denominator=denominator,
                threshold=threshold, gross_annual=threshold*additional,
                net_annual=threshold*additional*(1-p.s))

def van(p: Params, v: float) -> float:
    m=calculate(p)
    return v*m['denominator']-m['K']

def grid(extended=False):
    """Riproduce le griglie del paper, non quelle di un preset personalizzato."""
    keys=('d','rho','alpha','s','lam','r','g','TB')
    levels=((.02,.05,.10),(.2,.4,.6),(.3,.6,.9),(0,.25,.5),
            (0,.15,.3),(0,.03,.05),(.5,.6,.8,1) if extended else (.8,),
            (1,3,5,10) if extended else (5,))
    for values in product(*levels):
        p=replace(BASE,**dict(zip(keys,values)))
        yield p,calculate(p)
