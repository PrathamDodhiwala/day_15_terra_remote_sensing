import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from PIL import Image

st.set_page_config(page_title='TERRA | Earth Observation Studio', page_icon='🌿', layout='wide')

st.markdown('''<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');
html,body,[class*="css"],.stApp{font-family:'DM Sans',sans-serif;color:#19372e}
.stApp{background:#f5f5ef}
[data-testid="stSidebar"]{background:#123c30;border-right:1px solid #245a47}
[data-testid="stSidebar"] *,[data-testid="stSidebar"] label,[data-testid="stSidebar"] p,[data-testid="stSidebar"] span{color:#f5f9f2!important}
[data-testid="stSidebar"] [data-baseweb="radio"] label{color:#f5f9f2!important}
[data-testid="stSidebar"] [data-baseweb="radio"] label div{color:#f5f9f2!important}
[data-testid="stSidebar"] [data-baseweb="select"] *{color:#19372e!important}
[data-testid="stSidebar"] input{color:#19372e!important}
.block-container{max-width:1450px;padding-top:1.8rem}
h1,h2,h3{font-family:'Space Grotesk',sans-serif;color:#19372e}
.eyebrow{font-size:11px;letter-spacing:2px;font-weight:800;color:#397e5d;text-transform:uppercase}
.hero{background:linear-gradient(115deg,#dceadd 0%,#f5f5ef 65%,#d8e6d0 100%);border:1px solid #d0dfd0;border-radius:22px;padding:36px 38px;margin:14px 0 25px;position:relative;overflow:hidden}
.hero h1{font-size:clamp(34px,4vw,54px);letter-spacing:-2px;line-height:1.07;margin:8px 0 12px}
.hero p{color:#526c5c;font-size:14px;max-width:650px;line-height:1.7}
.stat{background:#fff;border:1px solid #dce5db;border-radius:15px;padding:18px;min-height:115px}
.stat .label{font-size:10px;letter-spacing:1.3px;font-weight:800;color:#658171;text-transform:uppercase}
.stat .value{font-size:29px;font-weight:800;color:#19372e;margin-top:7px;font-family:'Space Grotesk',sans-serif}
.stat .note{font-size:11px;color:#6a8574;margin-top:3px}
.section{font-size:21px;font-weight:800;letter-spacing:-.7px;color:#19372e;margin:20px 0 10px}
.tag{display:inline-block;background:#e0eddf;color:#28654d;border:1px solid #c6dfcb;border-radius:100px;padding:7px 12px;font-size:11px;font-weight:800}
.stButton>button,.stDownloadButton>button{background:#23674f!important;color:white!important;border-radius:9px;border:0;min-height:42px;font-weight:700}
.stButton>button:hover,.stDownloadButton>button:hover{background:#164735!important;color:white!important}
[data-testid="stAlert"] p{color:#19372e!important}
[data-testid="stMetric"]{background:#fff;border:1px solid #dce5db;border-radius:12px;padding:10px}
</style>''',unsafe_allow_html=True)

@st.cache_data(show_spinner=False)
def generate_scene(seed=21, size=220, change=0.13):
    rng=np.random.default_rng(seed)
    yy,xx=np.mgrid[0:size,0:size]
    xx=xx/size; yy=yy/size
    vegetation=(0.45+0.18*np.sin(xx*10)*np.cos(yy*8)+0.15*np.sin((xx+yy)*15)+rng.normal(0,.035,(size,size)))
    lake=((xx-.72)**2/.10**2+(yy-.25)**2/.15**2)<1
    road=np.abs(yy-(.64+.07*np.sin(xx*8)))<.025
    vegetation=np.clip(vegetation,0.02,.95)
    vegetation[lake]=.025
    vegetation[road]=.09
    red=np.clip(.32-.22*vegetation+rng.normal(0,.009,(size,size)),.02,.9)
    nir=np.clip(.22+.58*vegetation+rng.normal(0,.012,(size,size)),.02,.98)
    red[lake]=.09; nir[lake]=.045
    red[road]=.30; nir[road]=.28
    impact=np.exp(-(((xx-.36)/.19)**2+((yy-.52)/.22)**2)*2)
    veg2=np.clip(vegetation-change*impact+.025*np.sin(xx*7+yy*4),.01,.98)
    red2=np.clip(.32-.22*veg2+rng.normal(0,.009,(size,size)),.02,.9)
    nir2=np.clip(.22+.58*veg2+rng.normal(0,.012,(size,size)),.02,.98)
    red2[lake]=.09;nir2[lake]=.045
    red2[road]=.30;nir2[road]=.28
    return red,nir,red2,nir2

def ndvi(red,nir):
    return (nir-red)/(nir+red+1e-8)

def classify(values):
    return np.select([values<0,values<.2,values<.4,values<.6],[0,1,2,3],default=4)

CLASS_NAMES=['Non-vegetated / water-like','Very low vegetation','Sparse vegetation','Moderate vegetation','Dense vegetation']
CLASS_COLORS=['#547aa5','#d6c7a5','#e6db89','#8bb77a','#246b48']

def make_rgb_map(values):
    thresholds=[0,.2,.4,.6]
    indexes=np.digitize(values,thresholds)
    colors=np.array([[84,122,165],[214,199,165],[230,219,137],[139,183,122],[36,107,72]],dtype=np.uint8)
    return Image.fromarray(colors[indexes],'RGB')

def png_bytes(img):
    buf=io.BytesIO();img.save(buf,format='PNG');return buf.getvalue()

def histogram_chart(a,b=None):
    fig=go.Figure()
    fig.add_trace(go.Histogram(x=a.ravel()[::3],nbinsx=45,name='Baseline',marker_color='#2f8463',opacity=.8))
    if b is not None:
        fig.add_trace(go.Histogram(x=b.ravel()[::3],nbinsx=45,name='Follow-up',marker_color='#df9c50',opacity=.65))
    fig.update_layout(barmode='overlay',height=350,paper_bgcolor='white',plot_bgcolor='white',font_color='#19372e',margin=dict(l=15,r=15,t=25,b=20),xaxis_title='NDVI',yaxis_title='Pixel frequency',xaxis=dict(gridcolor='#e8eee7'),yaxis=dict(gridcolor='#e8eee7'))
    return fig

def stat(label,value,note):
    st.markdown(f'<div class="stat"><div class="label">{label}</div><div class="value">{value}</div><div class="note">{note}</div></div>',unsafe_allow_html=True)

with st.sidebar:
    st.markdown('## 🌿 TERRA')
    st.caption('EARTH OBSERVATION STUDIO / DAY 15')
    st.divider()
    page=st.radio('WORKSPACE',['Mission Control','Vegetation Atlas','Change Detection','Data & Export'],label_visibility='visible')
    st.divider()
    st.markdown('### SIMULATION SETTINGS')
    seed=st.number_input('Scene seed',min_value=1,max_value=9999,value=21,step=1)
    impact=st.slider('Simulated vegetation reduction',0.0,0.40,0.13,0.01)
    st.caption('Changes affect synthetic imagery only. No satellite API or real-world measurements.')
    st.divider()
    st.markdown('**ENGINE STATUS**')
    st.success('● Simulation ready')
    st.caption('NDVI · Red / NIR bands · 220 × 220 pixels')

red,nir,red2,nir2=generate_scene(int(seed),change=float(impact))
base=ndvi(red,nir)
follow=ndvi(red2,nir2)
delta=follow-base

st.markdown('<div class="eyebrow">FIELD NOTES / 015 · REMOTE SENSING</div>',unsafe_allow_html=True)
st.markdown('<div class="hero"><span class="tag">● LIVE LOCAL SIMULATION</span><h1>Observe the planet.<br>Understand the patterns.</h1><p>Explore simulated multispectral scenes, vegetation indices, and land-cover change through a visual Earth-observation workspace.</p></div>',unsafe_allow_html=True)

if page=='Mission Control':
    a,b,c,d=st.columns(4)
    with a:stat('Mean NDVI',f'{base.mean():.3f}','Baseline scene')
    with b:stat('Dense cover',f'{(base>=.6).mean()*100:.1f}%','Pixels with NDVI ≥ 0.60')
    with c:stat('Mean change',f'{delta.mean():+.3f}','Follow-up minus baseline')
    with d:stat('Scene size',f'{base.size:,}','Simulated pixels')
    st.markdown('<div class="section">Observation imagery</div>',unsafe_allow_html=True)
    l,r=st.columns(2)
    with l:
        st.markdown('**Baseline vegetation index**')
        st.image(make_rgb_map(base),caption='False-colour NDVI classification · baseline',use_container_width=True)
    with r:
        st.markdown('**Follow-up vegetation index**')
        st.image(make_rgb_map(follow),caption='False-colour NDVI classification · follow-up',use_container_width=True)
    st.markdown('<div class="section">Index distribution</div>',unsafe_allow_html=True)
    st.plotly_chart(histogram_chart(base,follow),use_container_width=True)
    st.info('These scenes are generated from mathematical patterns and random noise. They do not represent actual satellite imagery.')

elif page=='Vegetation Atlas':
    st.markdown('<div class="section">Vegetation classification atlas</div>',unsafe_allow_html=True)
    period=st.segmented_control('Observation period',['Baseline','Follow-up'],default='Baseline')
    current=base if period=='Baseline' else follow
    l,r=st.columns([1.15,1])
    with l:
        st.image(make_rgb_map(current),caption=f'{period} NDVI classes',use_container_width=True)
    with r:
        counts=np.bincount(classify(current).ravel(),minlength=5)
        frame=pd.DataFrame({'Class':CLASS_NAMES,'Pixels':counts,'Share (%)':counts/current.size*100})
        fig=px.bar(frame,x='Share (%)',y='Class',orientation='h',color='Class',color_discrete_sequence=CLASS_COLORS)
        fig.update_layout(height=350,showlegend=False,paper_bgcolor='white',plot_bgcolor='white',font_color='#19372e',margin=dict(l=15,r=10,t=15,b=15),yaxis=dict(autorange='reversed'),xaxis=dict(gridcolor='#e8eee7'))
        st.plotly_chart(fig,use_container_width=True)
        st.dataframe(frame.round(2),hide_index=True,use_container_width=True)
    st.caption('NDVI thresholds are illustrative. NDVI alone cannot reliably distinguish all land-cover types, especially water, soil and built surfaces.')

elif page=='Change Detection':
    st.markdown('<div class="section">Vegetation change analysis</div>',unsafe_allow_html=True)
    threshold=st.slider('Flag NDVI decrease greater than',0.02,0.30,0.08,0.01)
    affected=delta < -threshold
    l,r,c=st.columns(3)
    with l:stat('Affected pixels',f'{affected.sum():,}','Pixels crossing threshold')
    with r:stat('Affected share',f'{affected.mean()*100:.1f}%','Share of entire scene')
    with c:stat('Largest decrease',f'{delta.min():.3f}','Minimum pixel change')
    left,right=st.columns(2)
    with left:
        fig=px.imshow(delta,color_continuous_scale='RdYlGn',zmin=-.35,zmax=.35,aspect='equal',labels={'color':'NDVI change'})
        fig.update_layout(height=480,paper_bgcolor='white',font_color='#19372e',margin=dict(l=10,r=10,t=25,b=15),title='FOLLOW-UP − BASELINE')
        st.plotly_chart(fig,use_container_width=True)
    with right:
        mask=np.zeros((*affected.shape,3),dtype=np.uint8)
        mask[:]=[225,234,223]
        mask[affected]=[199,76,53]
        st.image(Image.fromarray(mask),caption='Coral pixels exceed the selected decline threshold',use_container_width=True)
        st.markdown('**Interpretation**')
        st.write('Negative NDVI change indicates lower relative NIR reflectance compared with red reflectance. In real studies, cloud masking, sensor calibration, seasonal timing and ground truth are essential before interpreting vegetation loss.')

else:
    st.markdown('<div class="section">Pixel-level analysis & exports</div>',unsafe_allow_html=True)
    yy,xx=np.indices(base.shape)
    frame=pd.DataFrame({'row':yy.ravel(),'column':xx.ravel(),'red_baseline':red.ravel(),'nir_baseline':nir.ravel(),'ndvi_baseline':base.ravel(),'red_followup':red2.ravel(),'nir_followup':nir2.ravel(),'ndvi_followup':follow.ravel(),'ndvi_change':delta.ravel()})
    st.dataframe(frame.head(200).round(4),hide_index=True,use_container_width=True)
    st.caption('Preview shows 200 rows; CSV contains every pixel.')
    c1,c2,c3=st.columns(3)
    with c1:st.download_button('Download pixel data CSV',frame.to_csv(index=False).encode('utf-8'),'terra_pixel_data.csv','text/csv',use_container_width=True)
    with c2:st.download_button('Download baseline NDVI PNG',png_bytes(make_rgb_map(base)),'terra_baseline_ndvi.png','image/png',use_container_width=True)
    with c3:st.download_button('Download follow-up NDVI PNG',png_bytes(make_rgb_map(follow)),'terra_followup_ndvi.png','image/png',use_container_width=True)
    st.markdown('**NDVI equation**')
    st.latex(r'NDVI = \frac{NIR - Red}{NIR + Red}')
    st.write('The application uses synthetic reflectance-like bands. It is designed for learning image processing and environmental analytics, not operational satellite monitoring.')

st.divider()
st.caption('TERRA / DAY 15 OF 60 · SYNTHETIC EARTH OBSERVATION · PYTHON + STREAMLIT')
