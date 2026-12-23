"""JUPITOR | Celestial Gravity & Galilean Moons Laboratory
A Streamlit mission-control interface for planetary exploration.

Orbital positions are simplified Keplerian estimates for visualization,
not precision navigation or operational spacecraft telemetry.
"""
from datetime import datetime, timezone
import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="JUPITOR | Celestial Laboratory",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# DESIGN SYSTEM
# ---------------------------------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
:root {
  --bg:#070b14; --panel:#101827; --panel2:#141f31; --line:rgba(148,163,184,.16);
  --text:#edf3ff; --muted:#91a1b9; --cyan:#56d9f5; --blue:#7195ff;
  --gold:#f3bd69; --green:#65dfb2; --red:#ff7d88;
}
html, body, [class*="css"] { font-family:'Manrope',sans-serif; }
.stApp { background:
  radial-gradient(ellipse at 75% 0%, rgba(40,74,128,.22), transparent 38%),
  radial-gradient(ellipse at 5% 30%, rgba(17,112,145,.10), transparent 35%), var(--bg);
  color:var(--text); }
[data-testid="stHeader"] { background:rgba(7,11,20,.86); }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#0d1523,#090f1a); border-right:1px solid var(--line); }
[data-testid="stSidebar"] * { color:var(--text); }
.block-container { padding-top:1.5rem; padding-bottom:3rem; max-width:1600px; }
h1,h2,h3 { color:var(--text)!important; letter-spacing:-.035em; }
h1 { font-size:2.15rem!important; font-weight:800!important; }
h2 { font-size:1.35rem!important; font-weight:750!important; }
h3 { font-size:1.02rem!important; font-weight:700!important; }
p, label, .stMarkdown { color:var(--text); }
small,.muted { color:var(--muted); }
div[data-testid="stMetric"] { background:linear-gradient(145deg,rgba(22,34,53,.94),rgba(12,21,35,.94));
  border:1px solid var(--line); padding:15px 17px; border-radius:15px; min-height:112px; }
div[data-testid="stMetricLabel"] { color:var(--muted); font-size:.78rem; }
div[data-testid="stMetricValue"] { color:var(--text); font-family:'DM Mono',monospace; font-size:1.55rem; }
div[data-testid="stMetricDelta"] { font-size:.75rem; }
div.stButton > button, div.stDownloadButton > button {
  border:1px solid rgba(86,217,245,.35); border-radius:10px; background:linear-gradient(120deg,#16334a,#172b47);
  color:#eafaff; font-weight:700; min-height:2.6rem; transition:all .2s ease;
}
div.stButton > button:hover, div.stDownloadButton > button:hover {
  border-color:var(--cyan); color:white; box-shadow:0 0 22px rgba(86,217,245,.13);
}
.stSelectbox [data-baseweb="select"] > div, .stTextInput input {
  background:#111d2d; border-color:var(--line); color:var(--text); border-radius:9px;
}
hr { border-color:var(--line); }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
div[data-testid="stTabs"] button { color:var(--muted); font-weight:700; }
div[data-testid="stTabs"] button[aria-selected="true"] { color:var(--cyan); }
.jup-brand { display:flex; align-items:center; gap:12px; padding:6px 2px 20px; }
.jup-mark { width:42px;height:42px;border-radius:14px;display:flex;align-items:center;justify-content:center;
  background:linear-gradient(145deg,#f6c879,#bb7939);color:#101827;font-size:24px;box-shadow:0 0 28px rgba(243,189,105,.2); }
.jup-name { font-size:1.18rem;font-weight:800;letter-spacing:.13em;color:#f3f6fc; }
.jup-sub { font: .63rem 'DM Mono',monospace;color:#91a1b9;letter-spacing:.13em;margin-top:2px; }
.eyebrow { color:var(--cyan);font:500 .68rem 'DM Mono',monospace;letter-spacing:.18em;text-transform:uppercase; }
.hero { border:1px solid rgba(113,149,255,.23); border-radius:20px; padding:25px 28px;
  background:linear-gradient(112deg,rgba(20,38,61,.97),rgba(12,22,37,.92) 58%,rgba(45,39,32,.62));
  position:relative;overflow:hidden; }
.hero:after { content:'♃'; position:absolute; right:34px;top:-47px;font-size:190px;line-height:1;
  color:rgba(243,189,105,.08);pointer-events:none; }
.hero-title { font-size:2rem;font-weight:800;letter-spacing:-.05em;color:#f4f7ff;margin:8px 0 4px; }
.hero-copy { color:#aab8cb;font-size:.9rem;max-width:650px;line-height:1.65; }
.panel { background:linear-gradient(145deg,rgba(18,29,46,.96),rgba(12,21,35,.96));
  border:1px solid var(--line);border-radius:16px;padding:18px 20px;margin-bottom:12px; }
.panel-title { color:#eaf1fb;font-size:.95rem;font-weight:800;margin-bottom:5px; }
.panel-sub { color:var(--muted);font-size:.75rem;line-height:1.5; }
.pill { display:inline-block;padding:5px 9px;border-radius:99px;font:500 .65rem 'DM Mono',monospace;
  letter-spacing:.07em;background:rgba(86,217,245,.10);color:var(--cyan);border:1px solid rgba(86,217,245,.2); }
.pill-gold { background:rgba(243,189,105,.10);color:var(--gold);border-color:rgba(243,189,105,.22); }
.status-dot { display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--green);margin-right:7px;box-shadow:0 0 10px var(--green); }
.moon-card { border:1px solid var(--line);border-radius:15px;padding:16px;background:rgba(17,28,44,.8);height:100%; }
.moon-orb { width:42px;height:42px;border-radius:50%;margin-bottom:12px;box-shadow:inset -9px -5px 12px rgba(0,0,0,.35),0 0 22px rgba(255,255,255,.08); }
.footer { color:#66758b;font: .65rem 'DM Mono',monospace;letter-spacing:.08em;padding-top:24px; }
@media(max-width:700px){ .hero-title{font-size:1.55rem}.hero{padding:20px}.block-container{padding-left:1rem;padding-right:1rem;} }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# SCIENCE DATA AND SIMPLE EPHEMERIS MODEL
# ---------------------------------------------------------------------------
PLANETS = {
    "Mercury": {"a":.387,"period":87.969,"color":"#a8a9ad","diameter":4879,"day":58.6,"moons":0,"type":"Terrestrial"},
    "Venus": {"a":.723,"period":224.701,"color":"#e8c27a","diameter":12104,"day":243.0,"moons":0,"type":"Terrestrial"},
    "Earth": {"a":1.0,"period":365.256,"color":"#5b9dff","diameter":12742,"day":1.0,"moons":1,"type":"Terrestrial"},
    "Mars": {"a":1.524,"period":686.98,"color":"#df8066","diameter":6779,"day":1.03,"moons":2,"type":"Terrestrial"},
    "Jupiter": {"a":5.203,"period":4332.59,"color":"#d7a77d","diameter":139820,"day":.414,"moons":95,"type":"Gas giant"},
    "Saturn": {"a":9.537,"period":10759.2,"color":"#dfc58f","diameter":116460,"day":.444,"moons":146,"type":"Gas giant"},
    "Uranus": {"a":19.191,"period":30688.5,"color":"#82cbd0","diameter":50724,"day":-.718,"moons":28,"type":"Ice giant"},
    "Neptune": {"a":30.07,"period":60182,"color":"#557ce2","diameter":49244,"day":.671,"moons":16,"type":"Ice giant"},
}
MOONS = {
    "Io": {"radius":1821.6,"distance":421700,"period":1.769,"color":"#e6b84d","diameter":3643,"note":"Volcanically active; tidal heating drives hundreds of volcanoes."},
    "Europa": {"radius":1560.8,"distance":671100,"period":3.551,"color":"#c7b89b","diameter":3122,"note":"An icy shell covers a global ocean and makes Europa a key astrobiology target."},
    "Ganymede": {"radius":2634.1,"distance":1070400,"period":7.155,"color":"#9a8877","diameter":5268,"note":"The largest moon in the Solar System and the only moon known to have its own magnetic field."},
    "Callisto": {"radius":2410.3,"distance":1882700,"period":16.689,"color":"#756c65","diameter":4821,"note":"Ancient, heavily cratered terrain preserves a record of early Solar System impacts."},
}
JUPITER_FACTS = [
    ("Cloud-top diameter","139,820 km"),("Mean distance from Sun","778.5 million km"),
    ("Orbital period","11.86 Earth years"),("Rotation period","9 h 56 min"),
    ("Known moons","95+ confirmed"),("Equatorial gravity","24.79 m/s²"),
]
def planet_position(name, day_offset=0):
    p = PLANETS[name]
    phase = 2 * math.pi * ((day_offset / p["period"]) % 1)
    return p["a"] * math.cos(phase), p["a"] * math.sin(phase)

def orbit_figure(selected="Jupiter"):
    fig = go.Figure()
    theta = np.linspace(0, 2*np.pi, 360)
    for name, p in PLANETS.items():
        x, y = p["a"]*np.cos(theta), p["a"]*np.sin(theta)
        fig.add_trace(go.Scatter(x=x,y=y,mode="lines",line=dict(color="rgba(135,158,190,.19)",width=1,dash="dot"),
                                 hoverinfo="skip",showlegend=False))
        px,py=planet_position(name, datetime.now(timezone.utc).timetuple().tm_yday)
        size = 12 if name == selected else 7
        fig.add_trace(go.Scatter(x=[px],y=[py],mode="markers+text",name=name,
            text=[name],textposition="top center",textfont=dict(size=10,color="#dbe6f5"),
            marker=dict(size=size,color=p["color"],line=dict(width=1,color="#eaf3ff")),
            hovertemplate=f"<b>{name}</b><br>Approx. orbital radius: {p['a']} AU<extra></extra>"))
    fig.add_trace(go.Scatter(x=[0],y=[0],mode="markers",name="Sun",
        marker=dict(size=19,color="#ffc66d",line=dict(color="#fff1c8",width=1)),
        hovertemplate="Sun<extra></extra>"))
    fig.update_layout(height=440,margin=dict(l=10,r=10,t=10,b=10),paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",font=dict(color="#b9c7da",family="Manrope"),
        xaxis=dict(visible=False,scaleanchor="y",scaleratio=1),yaxis=dict(visible=False),
        legend=dict(orientation="h",y=-.08,font=dict(size=9)),showlegend=False)
    return fig

def moon_orbit_figure(selected="Europa"):
    fig=go.Figure()
    theta=np.linspace(0,2*np.pi,300)
    for name,m in MOONS.items():
        r=m["distance"]/100000
        fig.add_trace(go.Scatter(x=r*np.cos(theta),y=r*np.sin(theta),mode="lines",
            line=dict(color="rgba(148,163,184,.24)",dash="dot",width=1),showlegend=False,hoverinfo="skip"))
        phase=2*np.pi*((datetime.now(timezone.utc).timestamp()/86400)/m["period"]%1)
        x,y=r*np.cos(phase),r*np.sin(phase)
        fig.add_trace(go.Scatter(x=[x],y=[y],mode="markers+text",name=name,text=[name],
            textposition="top center",textfont=dict(color="#dce7f5",size=11),
            marker=dict(size=13 if name==selected else 9,color=m["color"],line=dict(color="#f8fafc",width=1)),
            hovertemplate=f"<b>{name}</b><br>Mean distance: {m['distance']:,} km<extra></extra>"))
    fig.add_trace(go.Scatter(x=[0],y=[0],mode="markers",name="Jupiter",
        marker=dict(size=33,color="#c99466",line=dict(color="#f4d2a8",width=2)),
        hovertemplate="Jupiter<extra></extra>"))
    fig.update_layout(height=380,margin=dict(l=8,r=8,t=10,b=10),paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",font=dict(color="#b9c7da"),
        xaxis=dict(visible=False,scaleanchor="y",scaleratio=1),yaxis=dict(visible=False),showlegend=False)
    return fig

def relay_network_figure():
    nodes={"Earth":(0,0),"L1 relay":(1.5,1.0),"Jupiter orbiter":(3.4,.25),"Europa probe":(4.8,1.25),"Deep-space array":(3.1,-1.15)}
    edges=[("Earth","L1 relay"),("L1 relay","Jupiter orbiter"),("Jupiter orbiter","Europa probe"),("Jupiter orbiter","Deep-space array")]
    fig=go.Figure()
    for a,b in edges:
        fig.add_trace(go.Scatter(x=[nodes[a][0],nodes[b][0]],y=[nodes[a][1],nodes[b][1]],
            mode="lines",line=dict(color="rgba(86,217,245,.42)",width=2,dash="dash"),hoverinfo="skip",showlegend=False))
    for name,(x,y) in nodes.items():
        fig.add_trace(go.Scatter(x=[x],y=[y],mode="markers+text",text=[name],textposition="top center",
            textfont=dict(color="#dce7f5",size=10),marker=dict(size=19 if name=="Jupiter orbiter" else 14,
            color="#f3bd69" if name=="Jupiter orbiter" else "#56d9f5",line=dict(color="#eaf6ff",width=1)),
            hovertemplate=f"<b>{name}</b><extra></extra>",showlegend=False))
    fig.update_layout(height=300,margin=dict(l=10,r=10,t=15,b=10),paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",xaxis=dict(visible=False),yaxis=dict(visible=False),showlegend=False)
    return fig

# ---------------------------------------------------------------------------
# SIDEBAR / NAVIGATION
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="jup-brand"><div class="jup-mark">♃</div><div><div class="jup-name">JUPITOR</div><div class="jup-sub">CELESTIAL LABORATORY</div></div></div>',unsafe_allow_html=True)
    st.markdown('<span class="pill"><span class="status-dot"></span>MISSION SYSTEM READY</span>',unsafe_allow_html=True)
    st.markdown("---")
    page=st.radio("MISSION CONTROL",[
        "Overview","Solar System","Jupiter","Galilean Moons","Orbital Laboratory","6G Relay Network","Mission Data"
    ],label_visibility="visible")
    st.markdown("---")
    st.markdown('<div class="eyebrow">MISSION CLOCK · UTC</div>',unsafe_allow_html=True)
    st.markdown(f"**{datetime.now(timezone.utc).strftime('%H:%M:%S')}**")
    st.caption(datetime.now(timezone.utc).strftime("%d %B %Y"))
    st.markdown("---")
    st.caption("JUPITOR · CELESTIAL GRAVITY & GALILEAN MOONS LABORATORY")
    st.caption("Scientific visualization build 1.0")

# ---------------------------------------------------------------------------
# SHARED HEADER
# ---------------------------------------------------------------------------
st.markdown(f'<div class="eyebrow">JOVIAN EXPLORATION PROGRAM / {page.upper()}</div>',unsafe_allow_html=True)
if page=="Overview":
    st.markdown("""
    <div class="hero">
      <div class="eyebrow">DEEP SPACE · PLANETARY SCIENCE · COMMUNICATIONS</div>
      <div class="hero-title">Celestial Gravity &<br>Galilean Moons Laboratory</div>
      <div class="hero-copy">A unified mission-control workspace for exploring planetary motion,
      Jupiter's system, orbital mechanics and a conceptual deep-space relay architecture.</div>
      <div style="margin-top:17px"><span class="pill">JOVIAN SYSTEM</span>&nbsp; <span class="pill pill-gold">EXPLORATION MODE</span></div>
    </div>
    """,unsafe_allow_html=True)
    st.write("")
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Jupiter orbital radius","5.203 AU","778.5 million km")
    c2.metric("Jovian day","9h 56m","rapid rotation")
    c3.metric("Galilean moons","4","major moons")
    c4.metric("Relay architecture","5 nodes","concept model")
    left,right=st.columns([1.55,1])
    with left:
        st.markdown("### Solar system navigation")
        st.plotly_chart(orbit_figure(),use_container_width=True,config={"displayModeBar":False})
        st.caption("Simplified heliocentric orbit visualization. Distances are in astronomical units; not to scale in physical display.")
    with right:
        st.markdown("### Jupiter · mission target")
        st.markdown('<div class="panel"><div class="panel-title">The gas giant</div><div class="panel-sub">Jupiter dominates the outer planetary system with immense gravity, a complex magnetosphere and a diverse satellite system.</div></div>',unsafe_allow_html=True)
        for label,value in JUPITER_FACTS[:4]:
            st.markdown(f'<div style="display:flex;justify-content:space-between;padding:10px 2px;border-bottom:1px solid rgba(148,163,184,.12)"><span style="color:#91a1b9;font-size:.8rem">{label}</span><b style="font: .8rem DM Mono,monospace">{value}</b></div>',unsafe_allow_html=True)
    st.markdown("### Mission modules")
    cards=st.columns(3)
    modules=[("01","Solar System","Explore planetary positions and orbital periods."),("02","Galilean Moons","Compare Io, Europa, Ganymede and Callisto."),("03","Orbital Laboratory","Adjust orbital parameters and inspect model outputs.")]
    for col,(num,title,desc) in zip(cards,modules):
        with col:
            st.markdown(f'<div class="panel"><div class="eyebrow">MODULE {num}</div><div class="panel-title" style="margin-top:9px">{title}</div><div class="panel-sub">{desc}</div></div>',unsafe_allow_html=True)

elif page=="Solar System":
    st.title("Solar System Explorer")
    st.write("Planetary positions and orbital characteristics across the eight major planets.")
    selected=st.selectbox("Focus body",list(PLANETS.keys()),index=4)
    a,b=st.columns([1.5,1])
    with a:
        st.plotly_chart(orbit_figure(selected),use_container_width=True,config={"displayModeBar":False})
    with b:
        p=PLANETS[selected]
        st.markdown(f'<div class="panel"><div class="eyebrow">SELECTED BODY</div><div class="panel-title" style="font-size:1.5rem;margin-top:8px">{selected}</div><div class="panel-sub">{p["type"]}</div></div>',unsafe_allow_html=True)
        st.metric("Mean orbital radius",f'{p["a"]:.3f} AU')
        st.metric("Orbital period",f'{p["period"]:,.1f} days')
        st.metric("Diameter",f'{p["diameter"]:,} km')
        st.metric("Known moons",str(p["moons"]))
    rows=[{"Planet":n,"Class":p["type"],"Orbit (AU)":p["a"],"Period (days)":p["period"],"Diameter (km)":p["diameter"],"Moons":p["moons"]} for n,p in PLANETS.items()]
    st.markdown("### Planetary reference table")
    st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)

elif page=="Jupiter":
    st.title("Jupiter Mission Profile")
    st.markdown('<div class="hero"><div class="eyebrow">TARGET BODY · JUPITER</div><div class="hero-title">The giant of the outer Solar System</div><div class="hero-copy">A rapidly rotating gas giant with powerful gravity, intense radiation belts and a remarkable family of moons.</div></div>',unsafe_allow_html=True)
    st.write("")
    cols=st.columns(3)
    for i,(label,value) in enumerate(JUPITER_FACTS):
        cols[i%3].metric(label,value)
    l,r=st.columns([1.2,1])
    with l:
        st.markdown("### Jovian system overview")
        st.markdown('<div class="panel"><div class="panel-title">Atmosphere</div><div class="panel-sub">Alternating cloud bands, powerful jet streams and long-lived storms shape Jupiter\'s visible atmosphere. The Great Red Spot is a persistent anticyclonic storm.</div></div>',unsafe_allow_html=True)
        st.markdown('<div class="panel"><div class="panel-title">Magnetosphere</div><div class="panel-sub">Jupiter has the strongest planetary magnetic field in the Solar System, producing an extensive magnetosphere and intense radiation environment.</div></div>',unsafe_allow_html=True)
        st.markdown('<div class="panel"><div class="panel-title">Exploration context</div><div class="panel-sub">NASA\'s Juno mission studies Jupiter\'s gravity, magnetic field, atmosphere and interior. Europa Clipper is designed to investigate Europa\'s habitability potential.</div></div>',unsafe_allow_html=True)
    with r:
        st.markdown("### Galilean system")
        st.plotly_chart(moon_orbit_figure(),use_container_width=True,config={"displayModeBar":False})
        st.caption("Moon orbital distances are scaled for legibility. Orbital phases are illustrative.")

elif page=="Galilean Moons":
    st.title("Galilean Moons Observatory")
    st.write("Four major satellites discovered by Galileo Galilei in 1610. Select a moon to inspect its orbital and physical profile.")
    selected=st.selectbox("Select satellite",list(MOONS.keys()),index=1)
    cols=st.columns(4)
    for col,(name,m) in zip(cols,MOONS.items()):
        with col:
            active=name==selected
            st.markdown(f'<div class="moon-card" style="border-color:{"rgba(86,217,245,.65)" if active else "rgba(148,163,184,.16)"}"><div class="moon-orb" style="background:radial-gradient(circle at 32% 28%,#f4e6c5,{m["color"]} 55%,#343b48 100%)"></div><div class="panel-title">{name}</div><div class="panel-sub">{m["period"]} day orbit</div></div>',unsafe_allow_html=True)
    st.write("")
    l,r=st.columns([1.1,1])
    m=MOONS[selected]
    with l:
        st.markdown(f"### {selected} profile")
        st.metric("Mean orbital distance",f'{m["distance"]:,} km')
        st.metric("Orbital period",f'{m["period"]:.3f} days')
        st.metric("Mean radius",f'{m["radius"]:,.1f} km')
        st.metric("Diameter",f'{m["diameter"]:,} km')
        st.markdown(f'<div class="panel"><div class="eyebrow">SCIENCE NOTE</div><div class="panel-sub" style="margin-top:8px;color:#d8e3f2">{m["note"]}</div></div>',unsafe_allow_html=True)
    with r:
        st.markdown("### Orbital configuration")
        st.plotly_chart(moon_orbit_figure(selected),use_container_width=True,config={"displayModeBar":False})
        st.caption("Relative orbital geometry is simplified and is not a navigation ephemeris.")
    st.markdown("### Comparative science data")
    moon_df=pd.DataFrame([{"Moon":n,"Mean distance (km)":x["distance"],"Period (days)":x["period"],"Radius (km)":x["radius"],"Diameter (km)":x["diameter"]} for n,x in MOONS.items()])
    st.dataframe(moon_df,use_container_width=True,hide_index=True)

elif page=="Orbital Laboratory":
    st.title("Orbital Mechanics Laboratory")
    st.write("Explore a two-body circular-orbit approximation. Adjust altitude and central-body assumptions to see how orbital period changes.")
    c1,c2=st.columns(2)
    with c1:
        body=st.selectbox("Central body",["Earth","Jupiter"],index=1)
        altitude=st.slider("Orbital altitude (km)",100,2_000_000,500_000,step=10_000)
        inclination=st.slider("Inclination (degrees)",0,180,45)
    with c2:
        mass={"Earth":5.972e24,"Jupiter":1.898e27}[body]
        radius={"Earth":6371.0,"Jupiter":69911.0}[body]
        mu=6.67430e-20*mass
        orbital_radius=radius+altitude
        period_seconds=2*math.pi*math.sqrt((orbital_radius**3)/mu)
        velocity=math.sqrt(mu/orbital_radius)
        st.metric("Circular orbital period",f"{period_seconds/3600:.2f} hours")
        st.metric("Orbital velocity",f"{velocity:.2f} km/s")
        st.metric("Orbital radius",f"{orbital_radius:,.0f} km")
    theta=np.linspace(0,2*np.pi,300)
    fig=go.Figure()
    fig.add_trace(go.Scatter(x=orbital_radius*np.cos(theta),y=orbital_radius*np.sin(theta),mode="lines",line=dict(color="#56d9f5",width=2),name="Orbit"))
    fig.add_trace(go.Scatter(x=[0],y=[0],mode="markers",marker=dict(size=34,color="#d6a477"),name=body))
    fig.add_trace(go.Scatter(x=[orbital_radius],y=[0],mode="markers",marker=dict(size=11,color="#65dfb2"),name="Spacecraft"))
    fig.update_layout(height=380,margin=dict(l=10,r=10,t=10,b=10),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",font=dict(color="#b9c7da"),xaxis=dict(title="x (km)",scaleanchor="y"),yaxis=dict(title="y (km)"))
    st.plotly_chart(fig,use_container_width=True,config={"displayModeBar":False})
    st.markdown(f'<div class="panel"><div class="eyebrow">MODEL ASSUMPTIONS</div><div class="panel-sub">Ideal circular two-body orbit; spherical central body; no atmospheric drag, oblateness, third-body perturbations or radiation pressure. Inclination setting: {inclination}° (reported for mission configuration; 2D plot is illustrative).</div></div>',unsafe_allow_html=True)
    st.warning("Educational approximation only. Do not use these values for spacecraft navigation or mission operations.")

elif page=="6G Relay Network":
    st.title("Deep-Space 6G Relay Architecture")
    st.write("Conceptual communications topology for a future Earth-to-Jovian exploration network.")
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Network nodes","5","concept topology")
    c2.metric("Relay hops","3","Earth to probe")
    c3.metric("Link state","Conceptual","not connected")
    c4.metric("Service class","Deep space","architecture study")
    l,r=st.columns([1.45,1])
    with l:
        st.markdown("### Network topology")
        st.plotly_chart(relay_network_figure(),use_container_width=True,config={"displayModeBar":False})
    with r:
        st.markdown("### Link architecture")
        for name,desc in [
            ("Earth ground segment","Mission operations, uplink scheduling and science-data reception."),
            ("L1 relay concept","Intermediate relay node for architecture and latency studies."),
            ("Jupiter orbiter","Local data aggregation and store-and-forward relay."),
            ("Europa probe","Surface or low-altitude science platform concept."),
        ]:
            st.markdown(f'<div class="panel"><div class="panel-title">{name}</div><div class="panel-sub">{desc}</div></div>',unsafe_allow_html=True)
    st.info("This is a conceptual network visualization. It does not represent a deployed 6G network, measured link budget or live spacecraft connection.")
    with st.expander("Link-budget study inputs"):
        freq=st.number_input("Carrier frequency (GHz)",min_value=.1,max_value=300.0,value=26.0,step=.1)
        distance=st.number_input("Range (million km)",min_value=.001,max_value=1000.0,value=780.0,step=1.0)
        tx=st.number_input("Transmit power (dBm)",min_value=-30.0,max_value=80.0,value=40.0,step=1.0)
        gain=st.number_input("Combined antenna gain (dBi)",min_value=0.0,max_value=120.0,value=70.0,step=1.0)
        fspl=92.45+20*math.log10(freq)+20*math.log10(distance)
        rx=tx+gain-fspl
        st.metric("Free-space path loss",f"{fspl:.2f} dB")
        st.metric("Ideal received power",f"{rx:.2f} dBm")
        st.caption("Illustrative free-space calculation. Atmospheric, pointing, polarization, implementation, coding and noise effects are excluded.")

elif page=="Mission Data":
    st.title("Mission Data & Reference Library")
    st.write("Reference parameters used by the visual models in this build.")
    tab1,tab2,tab3=st.tabs(["Planets","Galilean moons","Model notes"])
    with tab1:
        st.dataframe(pd.DataFrame([{"Body":n,**p} for n,p in PLANETS.items()]),use_container_width=True,hide_index=True)
    with tab2:
        st.dataframe(pd.DataFrame([{"Moon":n,**m} for n,m in MOONS.items()]),use_container_width=True,hide_index=True)
    with tab3:
        st.markdown("""
        **Ephemeris visualization**
        - Planetary orbits use mean orbital radii and periods with a simplified circular model.
        - Displayed planetary positions are approximate phase estimates, not JPL Horizons ephemerides.
        - Moon orbital phases are illustrative and not synchronized to a high-precision epoch.

        **Orbital laboratory**
        - Circular two-body approximation using standard gravitational parameter estimates.
        - No perturbation, drag, oblateness or radiation-pressure modelling.

        **Communications**
        - Relay diagram is an architectural concept, not an operational network.
        - Free-space path loss uses the simplified Friis equation in dB.
        """)
    csv=pd.DataFrame([{"Planet":n,**p} for n,p in PLANETS.items()]).to_csv(index=False).encode("utf-8")
    st.download_button("Download planetary reference CSV",data=csv,file_name="jupitor_planetary_reference.csv",mime="text/csv")

st.markdown('<div class="footer">JUPITOR · CELESTIAL GRAVITY & GALILEAN MOONS LABORATORY · SCIENTIFIC VISUALIZATION / NOT FLIGHT SOFTWARE</div>',unsafe_allow_html=True)
