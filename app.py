"""Interfaccia Streamlit del simulatore, versione 1.0 base."""
from dataclasses import asdict
import csv
import io
import streamlit as st
import plotly.graph_objects as go
from model import BASE, PRESETS, Params, calculate

st.set_page_config(page_title='Fondo PMI | Policy Impact Simulator', page_icon='📊', layout='wide')

def fmt(x, decimals=3):
    return f'{x:,.{decimals}f}'.replace(',', '\u00a0').replace('.', ',')

def money(x): return f'{fmt(x)} mln €'
def pct(x): return f'{fmt(x*100)}%'

def load(p):
    for key,value in asdict(p).items():
        st.session_state[key] = value*100 if key in ('g','d','e','rho','alpha','r','s','lam') else (int(value) if key == 'TB' else float(value))
    st.session_state['v_percent']=.5

if 'L' not in st.session_state:
    load(BASE)

def apply_preset():
    load(PRESETS[st.session_state['preset']])

with st.sidebar:
    st.header('Parametri del modello')
    st.selectbox('Scenari della Tabella 12',list(PRESETS),key='preset',on_change=apply_preset)
    st.button('Applica scenario selezionato',on_click=apply_preset,use_container_width=True)
    st.button('Ripristina caso base',on_click=lambda:(load(BASE),st.session_state.update(preset=list(PRESETS)[0])),use_container_width=True)
    st.caption('Modifica liberamente le ipotesi. La scelta di un preset ripristina i relativi valori.')
    st.markdown('**Rischio e credito**')
    st.slider('Copertura g (%)',0.,100.,step=1.,key='g',help='Quota del prestito coperta dal garante pubblico.')
    st.slider('Default cumulato d (%)',0.,30.,step=1.,key='d',help='Quota del finanziato originario associata ai prestiti che diverranno insolventi.')
    st.slider('Recupero ρ (%)',0.,100.,step=1.,key='rho',help='Quota degli indennizzi recuperata dal garante.')
    st.slider('Addizionalità α (%)',1.,100.,step=1.,key='alpha',help='Credito iniziale aggiuntivo / finanziamento iniziale complessivo. Zero escluso perché la normalizzazione sarebbe indefinita.')
    st.markdown('**Valutazione sociale**')
    st.slider('Spiazzamento s (%)',0.,95.,step=1.,key='s',help='Quota dei benefici compensata da effetti negativi su altre imprese.')
    st.slider('Costo distorsivo λ (%)',0.,50.,step=1.,key='lam',help='Costo aggiuntivo per euro di costo fiscale netto; non è un’aliquota fiscale.')
    st.slider('Attualizzazione r (%)',0.,10.,step=.5,key='r')
    st.slider('Durata dei benefici Tᵦ (anni)',1,10,step=1,key='TB')
    st.slider('Ulteriori costi H (mln €)',0.,20.,step=.5,key='H',help='Costi reali netti attualizzati non già inclusi nei benefici o nello spiazzamento.')
    with st.expander('Altre ipotesi finanziarie'):
        st.number_input('Finanziamento L (mln €)',min_value=1.,max_value=100000.,step=100.,key='L')
        st.slider('Esposizione residua al default e (%)',0.,100.,step=1.,key='e')
        st.number_input('Gestione annua (mln €)',min_value=0.,max_value=1000.,step=.1,key='admin')
        st.number_input('Commissioni iniziali (mln €)',min_value=0.,max_value=1000.,step=.1,key='fee')
    st.caption('Escussioni all’anno 3; recuperi all’anno 5; gestione negli anni 1–5. Nessun rimborso esterno. Tempi fissi come nel paper, anche quando varia Tᵦ.')

p=Params(**{k: st.session_state[k]/100 if k in ('g','d','e','rho','alpha','r','s','lam') else st.session_state[k] for k in asdict(BASE)})
m=calculate(p)
st.title('Fondo PMI | Policy Impact Simulator')
st.caption('Matteo Baselice · Luigi Tiziano Credendino · Vito Pensiero | Università degli Studi di Napoli Federico II | v1.0')
st.markdown('**Simulatore del § 7.5 del paper** · Analisi del rischio, costo fiscale e pareggio sociale.')
st.info('Modello deterministico illustrativo. I valori sono ipotesi, non previsioni né stime causali del Fondo. Tutti gli importi sono in milioni di euro salvo diversa indicazione.')
if m['CF'] < 0 or m['K'] < 0:
    st.warning('Lo scenario genera un costo netto negativo. La formula lineare è applicata anche a questo caso (estensione algebrica); interpretare con cautela il beneficio distorsivo implicito e l’eventuale soglia negativa.')

c=st.columns(3)
c[0].metric('Credito iniziale aggiuntivo',money(m['additional']))
c[1].metric('Perdita attesa nominale',money(m['EL']))
c[2].metric('Costo fiscale attualizzato',money(m['CF']))
c=st.columns(3)
c[0].metric('Costo fiscale / euro aggiuntivo',f"{fmt(100*m['fiscal_ratio'])} cent.")
c[1].metric('Costo sociale K',money(m['K']))
c[2].metric('Soglia di pareggio v*',pct(m['threshold']))
st.caption('v* = beneficio reale annuo prima dello spiazzamento, normalizzato per euro di credito iniziale aggiuntivo.')

st.subheader('Pareggio sociale')
st.number_input('Beneficio annuo ipotizzato v (%)',min_value=-100.,max_value=100.,step=.05,format='%.4f',key='v_percent',help='Non è un tasso di interesse: misura i benefici reali incrementali del portafoglio al netto dei costi di produzione e investimento, prima dello spiazzamento, per euro di credito aggiuntivo.')
v=st.session_state['v_percent']/100
benefits=v*m['denominator']; net=benefits-m['K']
c=st.columns(3)
c[0].metric('Benefici attualizzati',money(benefits))
c[1].metric('VAN sociale',money(net))
c[2].metric('Beneficio annuo richiesto al pareggio',money(m['gross_annual']))
if abs(net)<.000001: st.info('Pareggio sociale nelle ipotesi selezionate.')
elif net>0: st.success('VAN positivo nelle ipotesi selezionate.')
else: st.warning('VAN negativo nelle ipotesi selezionate.')
# Grafico del VAN in funzione del beneficio v: visualizza anche soglie negative.
xs=[min(0.,100*m['threshold'],100*v),max(0.,100*m['threshold'],100*v)]
pad=max(.1,(xs[1]-xs[0])*.15)
xs=[xs[0]-pad,xs[1]+pad]
fig=go.Figure()
fig.add_trace(go.Scatter(x=xs,y=[x/100*m['denominator']-m['K'] for x in xs],mode='lines',name='VAN sociale',line=dict(color='#245C97',width=3)))
fig.add_hline(y=0,line_dash='dash',line_color='#7D8793')
fig.add_trace(go.Scatter(x=[100*m['threshold']],y=[0],mode='markers',name='Pareggio v*',marker=dict(color='#C47C22',size=11)))
fig.add_trace(go.Scatter(x=[100*v],y=[net],mode='markers',name='Scenario corrente',marker=dict(color='#16776B',size=11)))
fig.update_layout(height=360,margin=dict(l=12,r=12,t=15,b=12),xaxis_title='Beneficio reale annuo v (%)',yaxis_title='VAN sociale (mln €)',legend=dict(orientation='h',y=-.25),hovermode='closest')
st.plotly_chart(fig,use_container_width=True)

st.subheader('Composizione del costo fiscale')
fig2=go.Figure(go.Waterfall(x=['Escussioni','Recuperi','Gestione','Commissioni','Costo fiscale'],y=[m['pv_payout'],-m['pv_recovery'],m['pv_admin'],-p.fee,0],measure=['relative','relative','relative','relative','total'],increasing=dict(marker=dict(color='#BA7047')),decreasing=dict(marker=dict(color='#16776B')),totals=dict(marker=dict(color='#245C97')),connector=dict(line=dict(color='#A0AAB5'))))
fig2.update_layout(height=320,margin=dict(l=12,r=12,t=15,b=12),yaxis_title='Valore attuale (mln €)',showlegend=False)
st.plotly_chart(fig2,use_container_width=True)
st.caption(f"Costo sociale K = {money(m['pv_admin'])} di gestione reale + {money(m['distortion'])} di costo distorsivo + {money(p.H)} di ulteriori costi reali. I trasferimenti non sono conteggiati integralmente come costi sociali.")

with st.expander('Formule, ipotesi e limiti scientifici'):
    st.markdown('**Riferimento:** *Il Fondo di garanzia per le PMI: una valutazione ex post dell’accesso al credito, degli impatti economici e dei costi pubblici*, §§ 7.4–7.5, pp. 23–27, equazioni (2)–(5).')
    st.latex(r'EL_{om}=Lgde(1-\rho)')
    st.latex(r'CF=\frac{Lgde}{(1+r)^3}-\frac{Lgde\rho}{(1+r)^5}+A\sum_{t=1}^{5}(1+r)^{-t}-P')
    st.latex(r'K=PV(A)+\lambda CF+H')
    st.latex(r'v^*=\frac{K}{\alpha L(1-s)\sum_{t=1}^{T_B}(1+r)^{-t}}')
    st.latex(r'VAN=v\alpha L(1-s)\sum_{t=1}^{T_B}(1+r)^{-t}-K')
    st.markdown('Il modello omogeneo assume costi amministrativi annui A e commissioni iniziali P. La normalizzazione richiede α > 0 e s < 1. Non considera esplicitamente la dipendenza congiunta tra rischio, recuperi, copertura e addizionalità, né il valore di mercato del rischio sistematico. Il beneficio v è riferito all’intero portafoglio: può includere anche benefici reali di condizioni creditizie migliori a importo invariato. La soglia non è un rendimento finanziario. I controlli consentono anche scenari esterni alle griglie del paper; i loro limiti sono scelte di interfaccia, non intervalli empirici.')

# Esportazione della singola configurazione, con unità esplicite e frazioni non arrotondate.
row={**asdict(p),**m,'v_hypothetical':v,'PV_benefits':benefits,'VAN':net}
buffer=io.StringIO(); writer=csv.DictWriter(buffer,fieldnames=row.keys()); writer.writeheader(); writer.writerow(row)
st.download_button('Scarica scenario corrente (CSV)',buffer.getvalue(),file_name='scenario_fondo_pmi.csv',mime='text/csv')
st.caption('CSV: importi in milioni di euro, tassi e quote in frazioni (0,8 = 80%), durata in anni; separatore virgola e decimale punto. Versione 1.0 · Nessun dato personale richiesto.')
