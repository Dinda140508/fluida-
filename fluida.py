import math
import json
import streamlit as st
import streamlit.components.v1 as components

G = 9.81

NAVY = "#123653"
BLUE = "#087EAB"
CYAN = "#39A9DB"

st.set_page_config(
    page_title="FLUIDA",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown(
    """
    <style>
    .stApp { background: #F2F7FC; color: #17364F; }
    [data-testid="stHeader"] { background: rgba(242,247,252,.96); }
    [data-testid="stSidebar"] { background: #123653; }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span {
        color: #F4FAFF !important;
    }

    [data-testid="stSidebar"] h3 {
        color: #8AD8F3 !important;
    }

    h1, h2, h3, h4, p, label {
        color: #17364F;
    }

    [data-testid="stWidgetLabel"] p,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stCaptionContainer"] p {
        color: #294B63 !important;
    }

    input, textarea {
        color: #17364F !important;
        background: #FFFFFF !important;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #D9E7F1;
        padding: 13px;
        border-radius: 12px;
    }

    [data-testid="stMetricLabel"] {
        color: #294B63 !important;
    }

    [data-testid="stMetricValue"] {
        color: #087EAB !important;
    }

    div.stButton > button,
    div.stFormSubmitButton > button {
        background: #087EAB;
        color: #FFFFFF !important;
        border: 0;
        border-radius: 9px;
        min-height: 42px;
        font-weight: 600;
    }

    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover {
        background: #075F85;
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] div.stButton > button {
        width: 100%;
        background: #1D4968;
        color: #FFFFFF !important;
        border: 1px solid rgba(255,255,255,.18);
        text-align: left;
    }

    [data-testid="stSidebar"] div.stButton > button:hover {
        background: #087EAB;
        border-color: #8AD8F3;
    }

    .hero {
        background: linear-gradient(115deg,#123653,#087EAB,#39A9DB);
        padding: 28px 32px;
        border-radius: 18px;
        margin-bottom: 22px;
    }

    .hero h1 {
        color: #FFFFFF !important;
        font-size: 40px;
        margin: 0;
    }

    .hero p {
        color: #EAF7FD !important;
        margin-top: 8px;
    }

    .info-card {
        background: #FFFFFF;
        border: 1px solid #D9E7F1;
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }

    .note {
        background: #EAF5FB;
        padding: 14px;
        border-radius: 10px;
        border-left: 4px solid #39A9DB;
    }

    [data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #D9E7F1;
        border-radius: 10px;
    }

    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p {
        color: #17364F !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

def show_intro(title, description, formula):

    st.markdown(
        f"""
        <div class="hero">
            <h1>{title}</h1>
            <p>{description}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.latex(formula)

def show_formula_box(formula, steps):

    with st.expander("Lihat rumus dan proses perhitungan"):

        st.latex(formula)

        for step in steps:
            st.write(step)

def show_metrics(items):

    columns = st.columns(len(items))

    for column, item in zip(columns, items):
        column.metric(item[0], item[1])

def show_animation(kind, title, description, params=None):

    if params is None:
        params = {}

    animation_data = json.dumps(params)

    html = r"""
    <div style="font-family:Arial;background:#F5FAFE;border:1px solid #D9E7F1;border-radius:12px;padding:12px;">
        <div style="font-weight:bold;color:#123653;margin-bottom:8px;">__TITLE__</div>

        <canvas id="fluidCanvas" style="width:100%;height:270px;display:block"></canvas>

        <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
            <button id="play">▶ Play</button>
            <button id="pause">Ⅱ Pause</button>
            <button id="reset">↺ Reset</button>
            <input id="timeline" type="range" min="0" max="100" value="0" style="flex:1;min-width:120px">
            <span id="status" style="font-size:12px;color:#52758B">Siap diputar</span>
        </div>

        <div style="font-size:12px;color:#52758B;margin-top:8px;">__DESCRIPTION__</div>
    </div>

    <script>
    (() => {

        const canvas = document.getElementById("fluidCanvas");
        const ctx = canvas.getContext("2d");
        const slider = document.getElementById("timeline");
        const status = document.getElementById("status");

        const kind = "__KIND__";
        const p = __PARAMS__;

        let current = 0;
        let playing = false;
        let timer = null;

        const BLUE = "#087EAB";
        const NAVY = "#123653";
        const PALE = "#8AD8F3";
        const GOLD = "#E7B66A";

        const clamp = (x, a, b) => Math.max(a, Math.min(b, x));

        const text = (s, x, y, size=13, color=NAVY) => {
            ctx.fillStyle = color;
            ctx.font = size + "px Arial";
            ctx.fillText(s, x, y);
        };

        const arrow = (x1,y1,x2,y2,color=BLUE,width=3) => {

            const a = Math.atan2(y2-y1,x2-x1);

            ctx.strokeStyle=color;
            ctx.fillStyle=color;
            ctx.lineWidth=width;

            ctx.beginPath();
            ctx.moveTo(x1,y1);
            ctx.lineTo(x2,y2);
            ctx.stroke();

            ctx.beginPath();
            ctx.moveTo(x2,y2);

            ctx.lineTo(
                x2-9*Math.cos(a-0.45),
                y2-9*Math.sin(a-0.45)
            );

            ctx.lineTo(
                x2-9*Math.cos(a+0.45),
                y2-9*Math.sin(a+0.45)
            );

            ctx.closePath();
            ctx.fill();
        };

        function resize() {

            const rect = canvas.getBoundingClientRect();

            canvas.width = Math.max(300, rect.width);
            canvas.height = 270;

            draw();
        }

        function draw() {

            const w = canvas.width;
            const h = canvas.height;
            const phase = current / 100;

            ctx.clearRect(0,0,w,h);
            ctx.fillStyle = "#F5FAFE";
            ctx.fillRect(0,0,w,h);

            if (["pipe","venturi","bernoulli","pitot"].includes(kind)) {

                const d1 = Math.max(0.001,Number(p.d1 || p.diameter || 10));
                const d2 = Math.max(0.001,Number(p.d2 || d1));

                const v1 = Math.max(0.001,Number(p.v1 || p.velocity || 1));
                const v2 = Math.max(0.001,Number(p.v2 || v1));

                const narrow = (kind==="venturi" || kind==="bernoulli");

                const r1 = 48;
                const ratio = clamp(d2/d1,0.25,1.5);
                const r2 = narrow ? clamp(r1*ratio,15,65) : r1;

                const xL = 25;
                const xA = w*0.36;
                const xB = w*0.64;
                const xR = w-25;
                const cy = 135;

                const top = (x) =>
                    x<xA ? cy-r1 :
                    x<xB ? cy-(r1+(r2-r1)*(x-xA)/(xB-xA)) :
                    cy-r2;

                const bot = (x) =>
                    x<xA ? cy+r1 :
                    x<xB ? cy+(r1+(r2-r1)*(x-xA)/(xB-xA)) :
                    cy+r2;

                ctx.fillStyle = "#D8EFF9";
                ctx.beginPath();
                ctx.moveTo(xL,top(xL));

                for(let x=xL;x<=xR;x+=5) {
                    ctx.lineTo(x,top(x));
                }

                for(let x=xR;x>=xL;x-=5) {
                    ctx.lineTo(x,bot(x));
                }

                ctx.closePath();
                ctx.fill();

                ctx.strokeStyle=BLUE;
                ctx.lineWidth=3;
                ctx.stroke();

                const maxV = Math.max(v1,v2,0.1);

                for(let i=0;i<18;i++) {

                    let x = xL+(i/18)*(xR-xL);

                    for(let step=0;step<Math.floor(phase*100);step++) {

                        let localD = d1;

                        if(narrow && x>=xA && x<=xB) {

                            const portion = (x-xA)/(xB-xA);
                            localD = d1+(d2-d1)*portion;

                        } else if(narrow && x>xB) {

                            localD = d2;
                        }

                        const localV = v1*(d1/localD)*(d1/localD);

                        x += (localV/maxV)*(xR-xL)*0.012;

                        if(x>xR) {
                            x=xL+(x-xR);
                        }
                    }

                    const band = (i%5-2)*Math.min(13,r2*0.45);

                    let y = cy+band;
                    y = clamp(y,top(x)+7,bot(x)-7);

                    ctx.beginPath();
                    ctx.arc(x,y,3.2,0,Math.PI*2);
                    ctx.fillStyle=BLUE;
                    ctx.fill();
                }

                text("v₁ = "+v1.toFixed(2)+" m/s",xL+5,cy-r1-13);

                if(narrow) {
                    text("v₂ = "+v2.toFixed(2)+" m/s",xB+8,cy-r2-13);
                }

                if(kind==="bernoulli") {

                    const P1 = Number(p.p1||0);
                    const P2 = Number(p.p2||0);

                    text("P₁ = "+P1.toFixed(0)+" Pa",xL+5,230);
                    text("P₂ = "+P2.toFixed(0)+" Pa",xB+5,230);
                }

                if(kind==="pitot") {

                    const dp = Math.max(0,Number(p.dp||0));

                    ctx.strokeStyle=NAVY;
                    ctx.lineWidth=5;

                    ctx.beginPath();
                    ctx.moveTo(w*0.68,cy+5);
                    ctx.lineTo(w*0.68,cy-65);
                    ctx.lineTo(w*0.78,cy-65);
                    ctx.stroke();

                    arrow(w*0.68,cy-65,w*0.68,cy-95,NAVY,3);

                    text("Tekanan stagnasi",w*0.70,cy-105);
                    text("ΔP = "+dp.toFixed(2)+" Pa",w*0.68,cy+42);
                }

                if(kind==="pipe") {
                    text("Debit konstan sepanjang pipa",xL+5,35);
                }

                if(kind==="venturi") {
                    text("Penampang sempit: kecepatan naik, tekanan turun",xL+5,35);
                }
            }

            else if(kind==="pressure") {

                const depth = Math.max(0,Number(p.h||0));
                const rho = Math.max(0,Number(p.rho||1000));

                ctx.fillStyle=PALE;
                ctx.fillRect(55,35,w-110,190);

                ctx.strokeStyle=BLUE;
                ctx.lineWidth=3;
                ctx.strokeRect(55,35,w-110,190);

                text("Tekanan hidrostatis bertambah seiring kedalaman",68,23);

                for(let i=0;i<5;i++) {

                    const y = 62+i*37;
                    const fraction = (i+1)/5;

                    const len = 20+Math.min(
                        120,
                        depth*rho*G_SCALE()*fraction/1000
                    );

                    arrow(85,y,85+len,y,BLUE,2.5);

                    text(
                        "h = "+(depth*fraction).toFixed(2)+" m",
                        Math.min(w-115,100+len),
                        y+4,
                        11
                    );
                }

                text(
                    "Pₕ maksimum = "+(rho*9.81*depth).toFixed(1)+" Pa",
                    70,
                    250
                );
            }

            else if(kind==="hydraulic") {

                const a1 = Math.max(0.01,Number(p.a1||5));
                const a2 = Math.max(0.01,Number(p.a2||50));

                const ratio = clamp(a2/a1,0.2,5);

                const move = 18+Math.min(48,ratio*5)*Math.sin(phase*Math.PI*2);

                const ySmall = 135-move;
                const yLarge = 75-move/ratio;

                ctx.fillStyle=PALE;
                ctx.fillRect(w*.22,135,w*.16,80);
                ctx.fillRect(w*.62,75,w*.16,140);

                ctx.fillStyle="#DCEAF3";
                ctx.fillRect(w*.22,ySmall,w*.16,12);
                ctx.fillRect(w*.62,yLarge,w*.16,12);

                ctx.strokeStyle=NAVY;
                ctx.lineWidth=4;

                ctx.beginPath();
                ctx.moveTo(w*.30,ySmall+12);
                ctx.lineTo(w*.30,210);
                ctx.lineTo(w*.70,210);
                ctx.lineTo(w*.70,yLarge+12);
                ctx.stroke();

                arrow(w*.30,ySmall-28,w*.30,ySmall-5,BLUE,3);
                arrow(w*.70,yLarge-28,w*.70,yLarge-5,BLUE,3);

                text("A₁ = "+a1.toFixed(1)+" cm²",w*.18,35);
                text("A₂ = "+a2.toFixed(1)+" cm²",w*.60,35);

                text("Δx₂ lebih kecil saat A₂ lebih besar",w*.25,250,12);
            }

            else if(kind==="float") {

                const state = p.state||"Gaya apung";
                const rhoB = Number(p.rho_b||800);
                const rhoF = Number(p.rho_f||1000);

                const fraction = clamp(rhoB/rhoF,0.03,1.5);

                ctx.fillStyle=PALE;
                ctx.fillRect(30,100,w-60,130);

                ctx.strokeStyle=BLUE;
                ctx.lineWidth=3;

                ctx.beginPath();
                ctx.moveTo(30,100);
                ctx.lineTo(w-30,100);
                ctx.stroke();

                let objectY =
                    state==="Terapung" ? 100-70*fraction :
                    state==="Melayang" ? 105 :
                    state==="Tenggelam" ? 155 :
                    100-35;

                const objectH = 75;

                const submerged =
                    state==="Terapung" ? objectH*fraction :
                    state==="Melayang" ? objectH :
                    state==="Tenggelam" ? objectH :
                    clamp(Number(p.volume||0.01)*1000,20,70);

                ctx.fillStyle=GOLD;
                ctx.fillRect(w*.43,objectY,70,objectH);

                if(state==="Terapung") {

                    ctx.fillStyle=PALE;
                    ctx.fillRect(w*.43,100,70,Math.max(0,submerged));

                    ctx.strokeStyle=BLUE;
                    ctx.strokeRect(w*.43,objectY,70,objectH);
                }

                arrow(
                    w*.48,
                    objectY+objectH+20,
                    w*.48,
                    objectY+objectH-10,
                    BLUE,
                    3
                );

                arrow(
                    w*.57,
                    objectY-12,
                    w*.57,
                    objectY+18,
                    NAVY,
                    3
                );

                text(
                    state+" | ρ benda/ρ fluida = "+(rhoB/rhoF).toFixed(2),
                    45,
                    30
                );

                text("Gaya apung ke atas",w*.48,250,12);
            }


            else if(kind==="air") {

                const vt = Math.max(0,Number(p.vt||70));
                const vb = Math.max(0,Number(p.vb||60));

                const topSpeed = clamp(vt/Math.max(vt,vb,1),0,1);
                const bottomSpeed = clamp(vb/Math.max(vt,vb,1),0,1);

                const cx = w*.50;
                const cy = 145;

                ctx.fillStyle=GOLD;

                ctx.beginPath();
                ctx.moveTo(w*.25,cy);
                ctx.quadraticCurveTo(w*.50,cy-52,w*.78,cy-4);
                ctx.quadraticCurveTo(w*.52,cy+12,w*.25,cy);
                ctx.fill();

                ctx.strokeStyle=NAVY;
                ctx.lineWidth=2;
                ctx.stroke();

                for(let i=0;i<7;i++) {

                    const yTop = cy-65-i*8;
                    const yBottom = cy+35+i*8;

                    const speedTop = 0.5+topSpeed*0.9;
                    const speedBottom = 0.5+bottomSpeed*0.9;

                    const xTop = 25+((i*48+phase*150*speedTop)%(w-50));
                    const xBottom = 25+((i*48+phase*150*speedBottom)%(w-50));

                    ctx.strokeStyle=BLUE;
                    ctx.lineWidth=1.8;

                    ctx.beginPath();
                    ctx.moveTo(xTop,yTop);
                    ctx.quadraticCurveTo(cx,yTop-12,xTop+22,yTop);
                    ctx.stroke();

                    ctx.beginPath();
                    ctx.moveTo(xBottom,yBottom);
                    ctx.lineTo(xBottom+22,yBottom);
                    ctx.stroke();
                }

                arrow(cx,cy-78,cx,cy-43,BLUE,3);

                text("Udara atas: "+vt.toFixed(1)+" m/s",25,25);
                text("Udara bawah: "+vb.toFixed(1)+" m/s",25,250);

                text(
                    "ΔP model = "+Number(p.dp||0).toFixed(1)+" Pa",
                    w*.68,
                    25,
                    12
                );
            }

            else if(kind==="flow") {

                const re = Math.max(0,Number(p.re||0));
                const turbulence = clamp((re-2300)/1800,0,1);

                for(let i=0;i<8;i++) {

                    const y = 55+i*22;

                    ctx.beginPath();
                    ctx.moveTo(25,y);

                    for(let x=25;x<w-25;x+=8) {

                        const disturbance =
                            turbulence*(
                                7*Math.sin(x*.07+i*2+phase*8)
                                +4*Math.sin(x*.13+i+phase*12)
                            );

                        ctx.lineTo(x,y+disturbance);
                    }

                    ctx.strokeStyle=BLUE;
                    ctx.lineWidth=2;
                    ctx.stroke();
                }

                text("Re = "+re.toFixed(0),25,30);

                text(
                    re<2300 ? "Laminar" : re<=4000 ? "Transisi" : "Turbulen",
                    w-125,
                    30,
                    14
                );

                text(
                    "Pola gangguan meningkat sesuai bilangan Reynolds",
                    25,
                    250,
                    12
                );
            }

            else if(kind==="tank") {

                const height = Math.max(0.001,Number(p.height||2));

                const velocity = Math.max(
                    0,
                    Number(p.velocity||Math.sqrt(2*9.81*height))
                );

                const waterTop = clamp(210-height*45,35,170);
                const outY = 210;

                ctx.strokeStyle=BLUE;
                ctx.lineWidth=4;

                ctx.beginPath();
                ctx.moveTo(w*.18,25);
                ctx.lineTo(w*.18,225);
                ctx.lineTo(w*.53,225);
                ctx.lineTo(w*.53,outY);
                ctx.stroke();

                ctx.fillStyle=PALE;
                ctx.fillRect(w*.19,waterTop,w*.33,225-waterTop);

                ctx.strokeStyle=BLUE;
                ctx.lineWidth=2;

                ctx.beginPath();
                ctx.moveTo(w*.19,waterTop);
                ctx.lineTo(w*.52,waterTop);
                ctx.stroke();

                const range = clamp(
                    velocity/Math.max(1,Math.sqrt(2*9.81*height)),
                    0.2,
                    1.8
                );

                const jetLength = clamp(55+velocity*15,55,175);
                const jetDrop = clamp(15+height*8,15,75);

                ctx.strokeStyle=BLUE;
                ctx.lineWidth=5;

                ctx.beginPath();
                ctx.moveTo(w*.53,outY-5);

                ctx.quadraticCurveTo(
                    w*.70,
                    outY-jetDrop,
                    w*.53+jetLength,
                    outY+jetDrop
                );

                ctx.stroke();

                for(let i=0;i<10;i++) {

                    const t = (i/10+phase*range)%1;

                    const x = w*.53+t*jetLength;

                    const y =
                        outY-5
                        -jetDrop*Math.sin(t*Math.PI)
                        +jetDrop*t;

                    ctx.beginPath();
                    ctx.arc(x,y,3,0,Math.PI*2);
                    ctx.fillStyle=BLUE;
                    ctx.fill();
                }

                text(
                    "h = "+height.toFixed(2)+" m",
                    w*.22,
                    Math.max(18,waterTop-10)
                );

                text(
                    "v keluar = "+velocity.toFixed(2)+" m/s",
                    w*.57,
                    45
                );
            }

            slider.value=current;
        }

        function G_SCALE() {
            return 9.81;
        }

        function stop() {

            playing=false;

            if(timer!==null) {
                clearInterval(timer);
                timer=null;
            }
        }

        function play() {

            if(playing) return;

            if(current>=100) {
                current=0;
            }

            playing=true;
            status.textContent="Sedang berjalan";

            timer=setInterval(()=>{

                if(current>=100) {
                    stop();
                    status.textContent="Simulasi selesai";
                    return;
                }

                current+=1;
                draw();

            },45);
        }

        document.getElementById("play").addEventListener("click",play);

        document.getElementById("pause").addEventListener(
            "click",
            ()=>{
                stop();
                status.textContent="Dijeda";
            }
        );

        document.getElementById("reset").addEventListener(
            "click",
            ()=>{
                stop();
                current=0;
                draw();
                status.textContent="Diatur ulang";
            }
        );

        slider.addEventListener(
            "input",
            ()=>{
                stop();
                current=Number(slider.value);
                draw();
                status.textContent="Memilih waktu";
            }
        );

        window.addEventListener("resize",resize);

        resize();

    })();
    </script>
    """

    html = html.replace("__TITLE__", str(title))
    html = html.replace("__DESCRIPTION__", str(description))
    html = html.replace("__KIND__", str(kind))
    html = html.replace("__PARAMS__", animation_data)

    components.html(html, height=370, scrolling=False)

def home():

    show_intro(
        "FLUIDA",
        "Simulasi Fluida Statis dan Fluida Dinamis",
        "P_{fluida}\\;\\text{dan}\\;\\text{aliran fluida}"
    )

    st.subheader("Selamat datang!")

    st.write(
        "Aplikasi ini digunakan untuk mempelajari "
        "konsep fluida statis dan fluida dinamis "
        "melalui penjelasan, perhitungan, dan simulasi."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown(
            """
            <div class="info-card">
                <h3>Fluida Statis</h3>
                <p>
                Tekanan, Hukum Pascal, hidrolik,
                Hukum Archimedes, dan gaya apung.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col2:

        st.markdown(
            """
            <div class="info-card">
                <h3>Fluida Dinamis</h3>
                <p>
                Jenis aliran, debit, kontinuitas,
                Bernoulli, Venturi, Pitot,
                gaya angkat pesawat, dan Torricelli.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.subheader("Cara menggunakan aplikasi")

    st.write("1. Pilih materi pada menu sebelah kiri.")
    st.write("2. Masukkan nilai variabel yang tersedia.")
    st.write("3. Tekan tombol mulai simulasi.")
    st.write("4. Amati animasi dan hasil perhitungan.")
    st.write("5. Buka bagian rumus untuk melihat proses perhitungan.")

    st.info(
        "Visualisasi merupakan ilustrasi konsep. "
        "Hasil perhitungan menggunakan persamaan "
        "fisika sesuai asumsi setiap materi."
    )

def pressure():

    show_intro(
        "Tekanan Hidrostatis",
        "Tekanan fluida diam bertambah seiring kedalaman.",
        "P_h=\\rho gh"
    )

    with st.form("form_pressure"):

        c1, c2 = st.columns(2)

        rho = c1.number_input(
            "Massa jenis fluida ρ (kg/m³)",
            min_value=1.0,
            value=1000.0
        )

        h = c2.number_input(
            "Kedalaman h (m)",
            min_value=0.0,
            value=2.0
        )

        submitted = st.form_submit_button("▶ Mulai Simulasi")

    if submitted:

        pressure_value = rho * G * h

        st.session_state["pressure_result"] = (
            rho, h, pressure_value
        )

    result = st.session_state.get("pressure_result")

    if result:

        rho, h, p = result

        show_animation(
            "pressure",
            "Tekanan pada kedalaman berbeda",
            "Panjang panah menunjukkan tekanan yang bertambah sesuai kedalaman.",
            {"rho": rho, "h": h}
        )

        st.subheader("Hasil perhitungan")

        show_metrics([
            ("Tekanan hidrostatis", f"{p:,.2f} Pa"),
            ("Kedalaman", f"{h:.2f} m"),
            ("Massa jenis", f"{rho:.0f} kg/m³")
        ])

        show_formula_box(
            "P_h=\\rho gh",
            [
                f"Pₕ = {rho:.2f} × {G} × {h:.2f}",
                f"Pₕ = {p:.2f} Pa"
            ]
        )

        st.caption(
            "Tekanan ini adalah tekanan ukur "
            "(gauge), belum termasuk tekanan atmosfer."
        )

def pascal():

    show_intro(
        "Hukum Pascal dan Hidrolik",
        "Tekanan yang diberikan pada fluida tertutup "
        "diteruskan sama besar ke segala arah.",
        "\\frac{F_1}{A_1}=\\frac{F_2}{A_2}"
    )

    with st.form("form_pascal"):

        c1, c2 = st.columns(2)

        f1 = c1.number_input(
            "Gaya piston kecil F₁ (N)",
            min_value=0.01,
            value=100.0
        )

        a1 = c1.number_input(
            "Luas piston kecil A₁ (cm²)",
            min_value=0.01,
            value=5.0
        )

        a2 = c2.number_input(
            "Luas piston besar A₂ (cm²)",
            min_value=0.01,
            value=50.0
        )

        submitted = st.form_submit_button("▶ Hitung Gaya Hidrolik")

    if submitted:

        f2 = f1 * a2 / a1

        st.session_state["pascal_result"] = (
            f1, a1, a2, f2
        )

    result = st.session_state.get("pascal_result")

    if result:

        f1, a1, a2, f2 = result

        show_animation(
            "hydraulic",
            "Prinsip alat hidrolik",
            "Gerak piston mengikuti perbandingan luas penampang dan kekekalan volume fluida.",
            {"f1": f1, "a1": a1, "a2": a2, "f2": f2}
        )

        show_metrics([
            ("Gaya keluaran F₂", f"{f2:,.2f} N"),
            ("Tekanan sistem", f"{f1/(a1*1e-4):,.2f} Pa")
        ])

        show_formula_box(
            "\\frac{F_1}{A_1}=\\frac{F_2}{A_2}",
            [
                "F₂ = F₁ × A₂/A₁",
                f"F₂ = {f1:.2f} × {a2:.2f}/{a1:.2f}",
                f"F₂ = {f2:.2f} N"
            ]
        )

        st.caption(
            "Asumsi: sistem tertutup dan perbedaan "
            "ketinggian piston diabaikan."
        )

def archimedes():

    show_intro(
        "Hukum Archimedes dan Gaya Apung",
        "Benda yang tercelup mengalami gaya ke atas "
        "sebesar berat fluida yang dipindahkan.",
        "F_A=\\rho_f g V_{tercelup}"
    )

    with st.form("form_archimedes"):

        c1, c2 = st.columns(2)

        rho = c1.number_input(
            "Massa jenis fluida (kg/m³)",
            min_value=1.0,
            value=1000.0
        )

        volume = c2.number_input(
            "Volume tercelup (m³)",
            min_value=0.000001,
            value=0.01,
            format="%.6f"
        )

        submitted = st.form_submit_button("▶ Hitung Gaya Apung")

    if submitted:

        fa = rho * G * volume

        st.session_state["arch_result"] = (
            rho, volume, fa
        )

    result = st.session_state.get("arch_result")

    if result:

        rho, volume, fa = result

        show_animation(
            "float",
            "Gaya apung pada benda",
            "Volume fluida yang dipindahkan menentukan besar gaya apung.",
            {"volume": volume, "rho_f": rho}
        )

        show_metrics([
            ("Gaya apung", f"{fa:,.3f} N"),
            ("Volume tercelup", f"{volume:.6f} m³")
        ])

        show_formula_box(
            "F_A=\\rho_f g V",
            [
                f"Fₐ = {rho:.2f} × {G} × {volume:.6f}",
                f"Fₐ = {fa:.3f} N"
            ]
        )

def floating():

    show_intro(
        "Terapung, Melayang, dan Tenggelam",
        "Kondisi benda ditentukan dengan membandingkan "
        "massa jenis benda dan massa jenis fluida.",
        "\\rho_b\\;\\lessgtr\\;\\rho_f"
    )

    with st.form("form_floating"):

        c1, c2 = st.columns(2)

        rho_b = c1.number_input(
            "Massa jenis benda (kg/m³)",
            min_value=1.0,
            value=800.0
        )

        rho_f = c2.number_input(
            "Massa jenis fluida (kg/m³)",
            min_value=1.0,
            value=1000.0
        )

        submitted = st.form_submit_button("▶ Tentukan Kondisi Benda")

    if submitted:

        if rho_b < rho_f:
            state = "Terapung"

        elif math.isclose(rho_b, rho_f):
            state = "Melayang"

        else:
            state = "Tenggelam"

        st.session_state["floating_result"] = (
            rho_b, rho_f, state
        )

    result = st.session_state.get("floating_result")

    if result:

        rho_b, rho_f, state = result

        show_animation(
            "float",
            "Ilustrasi benda dalam fluida",
            f"Posisi benda mengikuti perbandingan massa jenis: {state}.",
            {"rho_b": rho_b, "rho_f": rho_f, "state": state}
        )

        st.success(f"Kondisi benda: {state}")

        show_metrics([
            ("Massa jenis benda", f"{rho_b:.1f} kg/m³"),
            ("Massa jenis fluida", f"{rho_f:.1f} kg/m³")
        ])

        if state == "Terapung":

            st.write(
                "Massa jenis benda lebih kecil "
                "daripada massa jenis fluida."
            )

        elif state == "Melayang":

            st.write(
                "Massa jenis benda sama dengan "
                "massa jenis fluida."
            )

        else:

            st.write(
                "Massa jenis benda lebih besar "
                "daripada massa jenis fluida."
            )

def flow_type():

    show_intro(
        "Aliran Laminar dan Turbulen",
        "Bilangan Reynolds digunakan untuk memperkirakan "
        "karakter aliran fluida dalam pipa.",
        "Re=\\frac{\\rho vD}{\\mu}"
    )

    with st.form("form_reynolds"):

        c1, c2 = st.columns(2)

        rho = c1.number_input(
            "Massa jenis ρ (kg/m³)",
            min_value=1.0,
            value=1000.0
        )

        velocity = c1.number_input(
            "Kecepatan v (m/s)",
            min_value=0.001,
            value=0.5
        )

        diameter = c2.number_input(
            "Diameter pipa D (m)",
            min_value=0.0001,
            value=0.02,
            format="%.4f"
        )

        viscosity = c2.number_input(
            "Viskositas dinamis μ (Pa·s)",
            min_value=0.000001,
            value=0.001,
            format="%.6f"
        )

        submitted = st.form_submit_button("▶ Analisis Jenis Aliran")

    if submitted:

        re = rho * velocity * diameter / viscosity

        if re < 2300:
            state = "Laminar"

        elif re <= 4000:
            state = "Transisi"

        else:
            state = "Turbulen"

        st.session_state["reynolds_result"] = (
            rho, velocity, diameter, viscosity, re, state
        )

    result = st.session_state.get("reynolds_result")

    if result:

        rho, velocity, diameter, viscosity, re, state = result

        show_animation(
            "flow",
            "Pola aliran fluida",
            "Gangguan pola aliran berubah mengikuti bilangan Reynolds hasil perhitungan.",
            {"re": re, "velocity": velocity, "diameter": diameter}
        )

        st.success(f"Perkiraan jenis aliran: {state}")

        show_metrics([
            ("Bilangan Reynolds", f"{re:,.1f}"),
            ("Kecepatan", f"{velocity:.3f} m/s")
        ])

        show_formula_box(
            "Re=\\frac{\\rho vD}{\\mu}",
            [
                f"Re = ({rho:.2f} × {velocity:.3f} × {diameter:.4f})/{viscosity:.6f}",
                f"Re = {re:.2f}"
            ]
        )

        st.caption(
            "Patokan pendekatan aliran dalam pipa: "
            "Re < 2300 laminar; 2300–4000 transisi; "
            "Re > 4000 turbulen."
        )

def debit():

    show_intro(
        "Debit Fluida",
        "Debit adalah volume fluida yang mengalir "
        "melalui penampang setiap satuan waktu.",
        "Q=\\frac{V}{t}=Av"
    )

    with st.form("form_debit"):

        c1, c2 = st.columns(2)

        diameter = c1.number_input(
            "Diameter pipa (cm)",
            min_value=0.1,
            value=10.0
        )

        velocity = c2.number_input(
            "Kecepatan aliran (m/s)",
            min_value=0.001,
            value=2.0
        )

        submitted = st.form_submit_button("▶ Hitung Debit")

    if submitted:

        d = diameter / 100
        area = math.pi * d**2 / 4
        q = area * velocity

        st.session_state["debit_result"] = (
            diameter, velocity, area, q
        )

    result = st.session_state.get("debit_result")

    if result:

        diameter, velocity, area, q = result

        show_animation(
            "pipe",
            "Aliran fluida dalam pipa",
            "Gerak partikel dipengaruhi kecepatan aliran hasil perhitungan debit.",
            {"diameter": diameter, "velocity": velocity, "q": q}
        )

        show_metrics([
            ("Luas penampang", f"{area:.6f} m²"),
            ("Debit", f"{q:.6f} m³/s"),
            ("Debit", f"{q*1000:.3f} L/s")
        ])

        show_formula_box(
            "Q=Av,\\quad A=\\frac{\\pi D^2}{4}",
            [
                f"D = {diameter/100:.4f} m",
                f"A = π × ({diameter/100:.4f})²/4",
                f"A = {area:.6f} m²",
                f"Q = {area:.6f} × {velocity:.3f}",
                f"Q = {q:.6f} m³/s"
            ]
        )

def continuity():

    show_intro(
        "Persamaan Kontinuitas",
        "Untuk aliran tunak fluida tak termampatkan, "
        "debit pada setiap penampang adalah sama.",
        "A_1v_1=A_2v_2"
    )

    with st.form("form_continuity"):

        c1, c2 = st.columns(2)

        d1 = c1.number_input(
            "Diameter pipa 1 (cm)",
            min_value=0.1,
            value=10.0
        )

        v1 = c1.number_input(
            "Kecepatan pipa 1 (m/s)",
            min_value=0.001,
            value=2.0
        )

        d2 = c2.number_input(
            "Diameter pipa 2 (cm)",
            min_value=0.1,
            value=5.0
        )

        submitted = st.form_submit_button("▶ Hitung Kecepatan Pipa 2")

    if submitted:

        a1 = math.pi * (d1/100)**2 / 4
        a2 = math.pi * (d2/100)**2 / 4

        v2 = a1 * v1 / a2
        q = a1 * v1

        st.session_state["continuity_result"] = (
            d1, v1, d2, a1, a2, v2, q
        )

    result = st.session_state.get("continuity_result")

    if result:

        d1, v1, d2, a1, a2, v2, q = result

        show_animation(
            "venturi",
            "Perubahan luas penampang pipa",
            "Kecepatan partikel pada bagian sempit mengikuti persamaan kontinuitas.",
            {"d1": d1, "d2": d2, "v1": v1, "v2": v2}
        )

        show_metrics([
            ("Kecepatan v₂", f"{v2:.3f} m/s"),
            ("Debit", f"{q:.6f} m³/s"),
            ("Luas A₁", f"{a1:.6f} m²"),
            ("Luas A₂", f"{a2:.6f} m²")
        ])

        show_formula_box(
            "A_1v_1=A_2v_2",
            [
                "v₂ = A₁v₁/A₂",
                f"v₂ = ({a1:.6f} × {v1:.3f})/{a2:.6f}",
                f"v₂ = {v2:.3f} m/s"
            ]
        )

def bernoulli():

    show_intro(
        "Hukum Bernoulli",
        "Pada aliran ideal, jumlah tekanan, energi kinetik "
        "per volume, dan energi potensial per volume tetap.",
        "P_1+\\frac12\\rho v_1^2+\\rho gh_1="
        "P_2+\\frac12\\rho v_2^2+\\rho gh_2"
    )

    with st.form("form_bernoulli"):

        c1, c2 = st.columns(2)

        rho = c1.number_input(
            "Massa jenis ρ (kg/m³)",
            min_value=1.0,
            value=1000.0
        )

        p1 = c1.number_input(
            "Tekanan P₁ (Pa)",
            min_value=0.0,
            value=200000.0,
            step=1000.0
        )

        v1 = c1.number_input(
            "Kecepatan v₁ (m/s)",
            min_value=0.0,
            value=2.0
        )

        h1 = c2.number_input(
            "Ketinggian h₁ (m)",
            value=0.0
        )

        v2 = c2.number_input(
            "Kecepatan v₂ (m/s)",
            min_value=0.0,
            value=5.0
        )

        h2 = c2.number_input(
            "Ketinggian h₂ (m)",
            value=0.0
        )

        submitted = st.form_submit_button("▶ Hitung Tekanan P₂")

    if submitted:

        p2 = (
            p1
            + 0.5 * rho * (v1**2 - v2**2)
            + rho * G * (h1 - h2)
        )

        st.session_state["bernoulli_result"] = (
            rho, p1, v1, h1, v2, h2, p2
        )

    result = st.session_state.get("bernoulli_result")

    if result:

        rho, p1, v1, h1, v2, h2, p2 = result

        show_animation(
            "bernoulli",
            "Hubungan tekanan, kecepatan, dan ketinggian",
            "Kecepatan dan label tekanan pada dua titik mengikuti hasil persamaan Bernoulli.",
            {"p1": p1, "p2": p2, "v1": v1, "v2": v2}
        )

        show_metrics([
            ("Tekanan P₂", f"{p2:,.2f} Pa"),
            ("Tekanan P₂", f"{p2/1000:,.3f} kPa"),
            ("Perubahan tekanan", f"{p2-p1:,.2f} Pa")
        ])

        show_formula_box(
            "P_2=P_1+\\frac12\\rho(v_1^2-v_2^2)+\\rho g(h_1-h_2)",
            [
                f"P₂ = {p1:.2f} + ½({rho:.2f})({v1:.2f}² − {v2:.2f}²) + ({rho:.2f})({G})({h1:.2f} − {h2:.2f})",
                f"P₂ = {p2:.2f} Pa"
            ]
        )

        st.caption(
            "Asumsi: aliran tunak, fluida tak termampatkan, "
            "dan kehilangan energi diabaikan."
        )

def venturi():

    show_intro(
        "Efek Venturi dan Tabung Venturi",
        "Penyempitan penampang meningkatkan kecepatan "
        "dan menurunkan tekanan statis pada pipa horizontal ideal.",
        "A_1v_1=A_2v_2,\\quad "
        "P_1-P_2=\\frac12\\rho(v_2^2-v_1^2)"
    )

    with st.form("form_venturi"):

        c1, c2 = st.columns(2)

        rho = c1.number_input(
            "Massa jenis fluida (kg/m³)",
            min_value=1.0,
            value=1000.0
        )

        d1 = c1.number_input(
            "Diameter besar D₁ (cm)",
            min_value=0.1,
            value=10.0
        )

        v1 = c2.number_input(
            "Kecepatan bagian besar v₁ (m/s)",
            min_value=0.001,
            value=2.0
        )

        d2 = c2.number_input(
            "Diameter sempit D₂ (cm)",
            min_value=0.1,
            value=5.0
        )

        submitted = st.form_submit_button("▶ Hitung Kondisi Venturi")

    if submitted:

        a1 = math.pi * (d1/100)**2 / 4
        a2 = math.pi * (d2/100)**2 / 4

        v2 = a1 * v1 / a2
        dp = 0.5 * rho * (v2**2 - v1**2)

        st.session_state["venturi_result"] = (
            rho, d1, d2, v1, v2, dp
        )

    result = st.session_state.get("venturi_result")

    if result:

        rho, d1, d2, v1, v2, dp = result

        show_animation(
            "venturi",
            "Aliran melalui tabung Venturi",
            "Partikel bergerak lebih cepat pada bagian sempit sesuai kontinuitas.",
            {"d1": d1, "d2": d2, "v1": v1, "v2": v2}
        )

        show_metrics([
            ("Kecepatan bagian sempit", f"{v2:.3f} m/s"),
            ("P₁ − P₂", f"{dp:,.2f} Pa"),
            ("Penurunan tekanan", f"{dp/1000:,.3f} kPa")
        ])

        show_formula_box(
            "v_2=\\frac{A_1v_1}{A_2},\\quad "
            "P_1-P_2=\\frac12\\rho(v_2^2-v_1^2)",
            [
                f"v₂ = {v2:.3f} m/s",
                f"P₁ − P₂ = ½ × {rho:.1f} × ({v2:.3f}² − {v1:.3f}²)",
                f"P₁ − P₂ = {dp:.2f} Pa"
            ]
        )

        st.caption(
            "Asumsi: pipa horizontal, aliran tunak, "
            "fluida ideal dan tak termampatkan."
        )

def pitot():

    show_intro(
        "Tabung Pitot",
        "Tabung Pitot memperkirakan kecepatan aliran "
        "dari selisih tekanan stagnasi dan tekanan statis.",
        "v=\\sqrt{\\frac{2(P_0-P)}{\\rho}}"
    )

    with st.form("form_pitot"):

        c1, c2 = st.columns(2)

        rho = c1.number_input(
            "Massa jenis fluida (kg/m³)",
            min_value=1.0,
            value=1.2
        )

        p = c1.number_input(
            "Tekanan statis P (Pa)",
            min_value=0.0,
            value=100.0
        )

        p0 = c2.number_input(
            "Tekanan stagnasi P₀ (Pa)",
            min_value=0.0,
            value=150.0
        )

        submitted = st.form_submit_button("▶ Hitung Kecepatan")

    if submitted:

        if p0 < p:

            st.error(
                "Tekanan stagnasi harus lebih besar "
                "atau sama dengan tekanan statis."
            )

        else:

            velocity = math.sqrt(2 * (p0-p) / rho)

            st.session_state["pitot_result"] = (
                rho, p0, p, velocity
            )

    result = st.session_state.get("pitot_result")

    if result:

        rho, p0, p, velocity = result

        show_animation(
            "pitot",
            "Pengukuran kecepatan dengan tabung Pitot",
            "Selisih tekanan stagnasi dan statis ditampilkan bersama kecepatan hasil ukur.",
            {"dp": p0-p, "velocity": velocity}
        )

        show_metrics([
            ("Kecepatan aliran", f"{velocity:.3f} m/s"),
            ("Selisih tekanan", f"{p0-p:.2f} Pa")
        ])

        show_formula_box(
            "v=\\sqrt{\\frac{2(P_0-P)}{\\rho}}",
            [
                f"v = √[2({p0:.2f} − {p:.2f})/{rho:.2f}]",
                f"v = {velocity:.3f} m/s"
            ]
        )

        st.caption("Model ideal mengabaikan rugi energi.")

def lift():

    show_intro(
        "Gaya Angkat Pesawat",
        "Model pengantar menghubungkan perbedaan "
        "kecepatan udara di atas dan bawah sayap "
        "dengan perbedaan tekanan.",
        "\\Delta P=\\frac12\\rho(v_{atas}^2-v_{bawah}^2),"
        "\\quad F_L=\\Delta P A"
    )

    with st.form("form_lift"):

        c1, c2 = st.columns(2)

        rho = c1.number_input(
            "Massa jenis udara (kg/m³)",
            min_value=0.01,
            value=1.2
        )

        vt = c1.number_input(
            "Kecepatan udara di atas sayap (m/s)",
            min_value=0.0,
            value=70.0
        )

        vb = c2.number_input(
            "Kecepatan udara di bawah sayap (m/s)",
            min_value=0.0,
            value=60.0
        )

        area = c2.number_input(
            "Luas sayap (m²)",
            min_value=0.01,
            value=20.0
        )

        submitted = st.form_submit_button("▶ Hitung Model Gaya Angkat")

    if submitted:

        dp = 0.5 * rho * (vt**2-vb**2)
        force = dp * area

        st.session_state["lift_result"] = (
            rho, vt, vb, area, dp, force
        )

    result = st.session_state.get("lift_result")

    if result:

        rho, vt, vb, area, dp, force = result

        show_animation(
            "air",
            "Aliran udara di sekitar sayap",
            "Perbandingan kecepatan udara atas dan bawah menentukan selisih tekanan pada model.",
            {"vt": vt, "vb": vb, "dp": dp, "force": force}
        )

        show_metrics([
            ("Selisih tekanan", f"{dp:,.2f} Pa"),
            ("Gaya angkat model", f"{force:,.2f} N")
        ])

        show_formula_box(
            "\\Delta P=\\frac12\\rho(v_{atas}^2-v_{bawah}^2),"
            "\\quad F_L=\\Delta P A",
            [
                f"ΔP = ½ × {rho:.2f} × ({vt:.2f}² − {vb:.2f}²)",
                f"ΔP = {dp:.2f} Pa",
                f"Fₗ = {dp:.2f} × {area:.2f}",
                f"Fₗ = {force:.2f} N"
            ]
        )

        st.warning(
            "Ini model pengantar yang disederhanakan. "
            "Gaya angkat nyata juga dipengaruhi bentuk "
            "airfoil, sudut serang, sirkulasi aliran, "
            "dan faktor aerodinamika lainnya."
        )

def torricelli():

    show_intro(
        "Hukum Torricelli",
        "Kecepatan ideal pancaran fluida dari lubang "
        "tangki bergantung pada tinggi permukaan fluida "
        "di atas lubang.",
        "v=\\sqrt{2gh},\\quad Q=Av"
    )

    with st.form("form_torricelli"):

        c1, c2 = st.columns(2)

        height = c1.number_input(
            "Tinggi permukaan dari lubang h (m)",
            min_value=0.001,
            value=2.0
        )

        diameter = c2.number_input(
            "Diameter lubang (cm)",
            min_value=0.01,
            value=2.0
        )

        submitted = st.form_submit_button("▶ Mulai Simulasi Torricelli")

    if submitted:

        velocity = math.sqrt(2*G*height)

        area = math.pi * (diameter/100)**2 / 4

        q = area * velocity

        st.session_state["torricelli_result"] = (
            height, diameter, velocity, area, q
        )

    result = st.session_state.get("torricelli_result")

    if result:

        height, diameter, velocity, area, q = result

        show_animation(
            "tank",
            "Pancaran air dari lubang tangki",
            "Kecepatan pancaran dan bentuk lintasan ilustratif mengikuti tinggi air dan hasil Torricelli.",
            {"height": height, "velocity": velocity, "q": q}
        )

        show_metrics([
            ("Kecepatan keluar", f"{velocity:.3f} m/s"),
            ("Luas lubang", f"{area:.6f} m²"),
            ("Debit", f"{q:.6f} m³/s")
        ])

        show_formula_box(
            "v=\\sqrt{2gh},\\quad Q=Av",
            [
                f"v = √(2 × {G} × {height:.3f})",
                f"v = {velocity:.3f} m/s",
                f"A = π × ({diameter/100:.4f})²/4",
                f"A = {area:.6f} m²",
                f"Q = {area:.6f} × {velocity:.3f}",
                f"Q = {q:.6f} m³/s"
            ]
        )

        st.caption(
            "Asumsi: tangki terbuka, kecepatan permukaan "
            "diabaikan, dan rugi energi diabaikan."
        )

if "menu" not in st.session_state:
    st.session_state["menu"] = "Beranda"

with st.sidebar:

    st.markdown("# 💧 FLUIDA")

    st.caption("Simulasi Fluida Statis dan Dinamis")

    if st.button("⌂  Beranda", key="nav_home", use_container_width=True):
        st.session_state["menu"] = "Beranda"

    st.markdown("### FLUIDA STATIS")

    for topic in [
        "Tekanan Hidrostatis",
        "Hukum Pascal dan Hidrolik",
        "Hukum Archimedes dan Gaya Apung",
        "Terapung, Melayang, dan Tenggelam"
    ]:

        if st.button(topic, key="nav_"+topic, use_container_width=True):
            st.session_state["menu"] = topic

    st.markdown("### FLUIDA DINAMIS")

    for topic in [
        "Jenis Aliran Laminar dan Turbulen",
        "Debit Fluida",
        "Persamaan Kontinuitas",
        "Hukum Bernoulli",
        "Venturi",
        "Tabung Pitot",
        "Gaya Angkat Pesawat",
        "Hukum Torricelli"
    ]:

        if st.button(topic, key="nav_"+topic, use_container_width=True):
            st.session_state["menu"] = topic

    st.markdown("---")

    st.caption("Program Pembelajaran Fisika")

menu = st.session_state["menu"]

if menu == "Beranda":
    home()

elif menu == "Tekanan Hidrostatis":
    pressure()

elif menu == "Hukum Pascal dan Hidrolik":
    pascal()

elif menu == "Hukum Archimedes dan Gaya Apung":
    archimedes()

elif menu == "Terapung, Melayang, dan Tenggelam":
    floating()

elif menu == "Jenis Aliran Laminar dan Turbulen":
    flow_type()

elif menu == "Debit Fluida":
    debit()

elif menu == "Persamaan Kontinuitas":
    continuity()

elif menu == "Hukum Bernoulli":
    bernoulli()

elif menu == "Venturi":
    venturi()

elif menu == "Tabung Pitot":
    pitot()

elif menu == "Gaya Angkat Pesawat":
    lift()

elif menu == "Hukum Torricelli":
    torricelli()

st.markdown("---")

st.caption(
    "FLUIDA | Simulasi Fluida Statis dan Fluida Dinamis"
)

st.caption(
    "Visualisasi bersifat ilustratif. "
    "Perhitungan mengikuti persamaan fisika "
    "dan asumsi setiap materi."
)