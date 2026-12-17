import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle
import math
import numpy as np
from io import BytesIO

st.set_page_config(
    page_title="FLUIDSIM | Virtual Physics Lab",
    page_icon="💧",
    layout="wide")

st.markdown("""
<style>
.stApp {
    background-color: #F2F7FC;}

section[data-testid="stSidebar"] {
    background-color: #102B46;}

section[data-testid="stSidebar"] * {
    color: white !important;}

.main-title {
    background: linear-gradient(120deg, #102B46, #147DAB);
    padding: 28px;
    border-radius: 18px;
    color: white;
    margin-bottom: 22px;}

.main-title h1 {
    color: white;
    font-size: 42px;}

.main-title p {
    color: #D8ECF8;}

div.stButton > button {
    background-color: #087EAB;
    color: white;
    border-radius: 9px;
    border: none;
    padding: 10px 20px;}

div.stButton > button:hover {
    background-color: #075E83;
    color: white;}
</style>
""", unsafe_allow_html=True)

g = 9.81

def animasi_pipa(d1, d2, v1, v2, judul):

    fig, ax = plt.subplots(figsize=(10, 4))

    fig.patch.set_facecolor("#EAF5FC")
    ax.set_facecolor("#EAF5FC")

    diameter_maks = max(d1, d2)

    radius1 = 0.7 * d1 / diameter_maks
    radius2 = 0.7 * d2 / diameter_maks

    x = np.linspace(0, 10, 200)

    radius = np.interp(
        x,
        [0, 2, 4, 6, 8, 10],
        [
            radius1,
            radius1,
            (radius1 + radius2) / 2,
            radius2,
            radius2,
            radius2
        ]
    )

    ax.fill_between(
        x,
        -radius,
        radius,
        color="#74C9EF",
        alpha=0.45
    )

    ax.plot(
        x, radius,
        color="#087EAB",
        linewidth=3
    )

    ax.plot(
        x, -radius,
        color="#087EAB",
        linewidth=3
    )

    ax.axvline(
        2, color="#7299B1",
        linestyle="--"
    )

    ax.axvline(
        8, color="#7299B1",
        linestyle="--"
    )

    ax.text(
        1, 1.0,
        f"D1 = {d1:.1f} cm",
        ha="center",
        color="#123653"
    )

    ax.text(
        8.5, radius2 + 0.25,
        f"D2 = {d2:.1f} cm",
        ha="center",
        color="#123653"
    )

    ax.text(
        1, -1.1,
        f"v1 = {v1:.2f} m/s",
        ha="center",
        color="#123653"
    )

    ax.text(
        8.5, -1.1,
        f"v2 = {v2:.2f} m/s",
        ha="center",
        color="#123653"
    )

    posisi_awal = np.linspace(0, 10, 22)

    posisi_y = np.linspace(-0.7, 0.7, 22)

    partikel = ax.scatter(
        posisi_awal,
        posisi_y,
        s=32,
        color="#087EAB",
        edgecolors="white",
        linewidths=0.5
    )

    ax.set_title(
        judul,
        fontsize=15,
        fontweight="bold",
        color="#123653"
    )

    ax.set_xlim(0, 10)
    ax.set_ylim(-1.5, 1.5)
    ax.axis("off")

    def update(frame):

        posisi = (
            posisi_awal + frame * 0.12
        ) % 10

        diameter_lokal = np.interp(
            posisi,
            x,
            np.interp(
                x,
                [0, 2, 4, 6, 8, 10],
                [
                    d1,
                    d1,
                    (d1 + d2) / 2,
                    d2,
                    d2,
                    d2
                ]
            )
        )

        kecepatan_lokal = (
            v1 * (d1 / diameter_lokal)**2
        )

        posisi = (
            posisi + kecepatan_lokal * 0.025
        ) % 10

        radius_lokal = np.interp(
            posisi,
            x,
            radius
        )

        posisi_y_baru = (
            posisi_y / 0.7
        ) * radius_lokal * 0.7

        partikel.set_offsets(
            np.column_stack(
                (posisi, posisi_y_baru)
            )
        )

        return (partikel,)

    animasi = FuncAnimation(
        fig,
        update,
        frames=35,
        interval=70,
        blit=True
    )

    buffer = BytesIO()

    animasi.save(
        buffer,
        writer=PillowWriter(fps=12)
    )

    plt.close(fig)

    buffer.seek(0)

    return buffer

def animasi_tangki(h, v):

    fig, ax = plt.subplots(figsize=(8, 5))

    fig.patch.set_facecolor("#EAF5FC")
    ax.set_facecolor("#EAF5FC")

    hole_y = 1.2

    surface_y = hole_y + h * 0.7

    surface_y = min(surface_y, 5.7)

    ax.add_patch(
        Rectangle(
            (0.5, 0.5),
            3,
            5.5,
            fill=False,
            edgecolor="#087EAB",
            linewidth=3
        )
    )

    ax.add_patch(
        Rectangle(
            (0.52, 0.52),
            2.96,
            surface_y - 0.52,
            color="#74C9EF",
            alpha=0.55
        )
    )

    ax.plot(
        [0.5, 3.5],
        [surface_y, surface_y],
        color="#087EAB",
        linewidth=2
    )

    ax.add_patch(
        Rectangle(
            (3.5, hole_y - 0.12),
            0.25,
            0.24,
            color="#123653"
        )
    )

    ax.text(
        2,
        6.2,
        "TANGKI AIR",
        ha="center",
        fontsize=12,
        fontweight="bold",
        color="#123653"
    )

    ax.annotate(
        "",
        xy=(1.1, surface_y),
        xytext=(1.1, hole_y),
        arrowprops=dict(
            arrowstyle="<->",
            color="#123653",
            linewidth=1.8
        )
    )

    ax.text(
        1.25,
        (surface_y + hole_y) / 2,
        f"h = {h:.2f} m",
        fontsize=12,
        color="#123653"
    )

    waktu = np.linspace(
        0,
        0.8,
        100
    )

    skala = 0.25

    x_lintasan = (
        3.75 + v * waktu * skala
    )

    y_lintasan = (
        hole_y
        - 0.5 * g * waktu**2 * skala
    )

    ax.plot(
        x_lintasan,
        y_lintasan,
        color="#36A9E1",
        alpha=0.35,
        linewidth=4
    )

    partikel = ax.scatter(
        [],
        [],
        s=45,
        color="#087EAB"
    )

    ax.set_title(
        "Visualisasi Pancaran Air",
        fontsize=15,
        fontweight="bold",
        color="#123653"
    )

    ax.set_xlim(0, 9)
    ax.set_ylim(0, 7)
    ax.axis("off")

    def update(frame):

        indeks = (
            np.arange(0, 65, 5) + frame
        )

        indeks = indeks[
            indeks < len(waktu)
        ]

        posisi_x = x_lintasan[indeks]

        posisi_y = y_lintasan[indeks]

        partikel.set_offsets(
            np.column_stack(
                (posisi_x, posisi_y)
            )
        )

        return (partikel,)

    animasi = FuncAnimation(
        fig,
        update,
        frames=35,
        interval=70,
        blit=True
    )

    buffer = BytesIO()

    animasi.save(
        buffer,
        writer=PillowWriter(fps=12)
    )

    plt.close(fig)

    buffer.seek(0)

    return buffer

with st.sidebar:

    st.markdown("# 💧 FLUIDSIM")

    st.caption("VIRTUAL PHYSICS LAB")

    st.divider()

    menu = st.radio(
        "PILIH LABORATORIUM",
        [
            "Beranda",
            "Debit Fluida",
            "Persamaan Kontinuitas",
            "Hukum Bernoulli",
            "Hukum Torricelli"
        ]
    )

    st.divider()

    st.caption("FLUIDSIM PROJECT")
    st.caption("Interactive Fluid Dynamics")

st.markdown("""
<div class="main-title">
    <h1>💧 FLUIDSIM</h1>
    <h3>Fluid Dynamics Laboratory</h3>
    <p>
        Eksplorasi fenomena fluida dinamis
        melalui eksperimen, visualisasi,
        dan perhitungan fisika.
    </p>
</div>
""", unsafe_allow_html=True)

if menu == "Beranda":

    st.header("Selamat Datang di FLUIDSIM")

    st.write(
        "Pilih salah satu laboratorium untuk "
        "memulai eksperimen fluida dinamis."
    )

    col1, col2 = st.columns(2)

    with col1:

        st.info(
            "**01. Debit Fluida**\n\n"
            "Pelajari volume fluida yang mengalir "
            "setiap satuan waktu."
        )

        st.info(
            "**02. Persamaan Kontinuitas**\n\n"
            "Amati perubahan kecepatan fluida "
            "pada penampang berbeda."
        )

    with col2:

        st.info(
            "**03. Hukum Bernoulli**\n\n"
            "Pelajari hubungan tekanan, kecepatan, "
            "dan ketinggian."
        )

        st.info(
            "**04. Hukum Torricelli**\n\n"
            "Amati kecepatan air yang keluar "
            "dari lubang tangki."
        )

    st.divider()

    st.subheader("Tujuan Pembelajaran")

    st.write(
        "1. Memahami konsep dasar fluida dinamis.\n\n"
        "2. Menghubungkan persamaan fisika "
        "dengan fenomena nyata.\n\n"
        "3. Melakukan percobaan melalui input variabel.\n\n"
        "4. Menganalisis perubahan hasil perhitungan."
    )


elif menu == "Debit Fluida":

    st.header("01 | Debit Fluida")

    st.write(
        "Pelajari jumlah volume fluida yang "
        "melewati penampang setiap satuan waktu."
    )

    col1, col2 = st.columns(2)

    with col1:

        diameter = st.number_input(
            "Diameter pipa (cm)",
            min_value=0.1,
            value=10.0
        )

        kecepatan = st.number_input(
            "Kecepatan fluida (m/s)",
            min_value=0.1,
            value=2.0
        )

    with col2:

        st.latex(r"Q=A \times v")

        st.write("Keterangan:")
        st.write("- Q = Debit (m³/s)")
        st.write("- A = Luas penampang (m²)")
        st.write("- v = Kecepatan (m/s)")

    diameter_m = diameter / 100

    luas = math.pi * diameter_m**2 / 4

    debit = luas * kecepatan

    st.divider()

    st.subheader("Visualisasi Aliran")

    animasi = animasi_pipa(
        diameter,
        diameter,
        kecepatan,
        kecepatan,
        "Aliran Fluida dalam Pipa"
    )

    st.image(
        animasi,
        caption="Animasi partikel air dalam pipa",
        use_container_width=True
    )

    st.subheader("Hasil Eksperimen")

    col1, col2 = st.columns(2)

    col1.metric(
        "Luas Penampang",
        f"{luas:.5f} m²"
    )

    col2.metric(
        "Debit Fluida",
        f"{debit:.5f} m³/s"
    )

    with st.expander("Lihat proses perhitungan"):

        st.write(
            f"A = π × ({diameter_m:.3f})² / 4"
        )

        st.write(f"A = {luas:.5f} m²")

        st.write(
            f"Q = {luas:.5f} × {kecepatan:.2f}"
        )

        st.success(
            f"Q = {debit:.5f} m³/s"
        )

elif menu == "Persamaan Kontinuitas":

    st.header("02 | Persamaan Kontinuitas")

    st.write(
        "Amati perubahan kecepatan fluida "
        "ketika melewati pipa berbeda diameter."
    )

    col1, col2 = st.columns(2)

    with col1:

        d1 = st.number_input(
            "Diameter pipa pertama (cm)",
            min_value=0.1,
            value=10.0
        )

        v1 = st.number_input(
            "Kecepatan awal (m/s)",
            min_value=0.1,
            value=2.0
        )

    with col2:

        d2 = st.number_input(
            "Diameter pipa kedua (cm)",
            min_value=0.1,
            value=5.0
        )

        st.latex(r"A_1v_1=A_2v_2")

    A1 = math.pi * (d1 / 100)**2 / 4

    A2 = math.pi * (d2 / 100)**2 / 4

    v2 = A1 * v1 / A2

    Q = A1 * v1

    st.divider()

    st.subheader("Visualisasi Perubahan Aliran")

    animasi = animasi_pipa(
        d1,
        d2,
        v1,
        v2,
        "Persamaan Kontinuitas"
    )

    st.image(
        animasi,
        caption="Partikel air bergerak melalui pipa",
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Kecepatan awal",
        f"{v1:.2f} m/s"
    )

    col2.metric(
        "Kecepatan akhir",
        f"{v2:.2f} m/s"
    )

    col1.metric(
        "Luas penampang 1",
        f"{A1:.5f} m²"
    )

    col2.metric(
        "Luas penampang 2",
        f"{A2:.5f} m²"
    )

    st.metric(
        "Debit fluida",
        f"{Q:.5f} m³/s"
    )

    if d2 < d1:

        st.success(
            "Diameter mengecil sehingga "
            "kecepatan aliran meningkat."
        )

    elif d2 > d1:

        st.info(
            "Diameter membesar sehingga "
            "kecepatan aliran menurun."
        )

    else:

        st.info(
            "Diameter sama sehingga "
            "kecepatan aliran tetap."
        )

elif menu == "Hukum Bernoulli":

    st.header("03 | Hukum Bernoulli")

    st.write(
        "Amati hubungan tekanan, kecepatan, "
        "dan ketinggian fluida pada dua titik."
    )

    rho = st.number_input(
        "Massa jenis fluida (kg/m³)",
        min_value=0.1,
        value=1000.0
    )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Titik 1")

        p1 = st.number_input(
            "Tekanan awal (Pa)",
            min_value=0.0,
            value=200000.0
        )

        v1 = st.number_input(
            "Kecepatan awal (m/s)",
            min_value=0.0,
            value=2.0
        )

        h1 = st.number_input(
            "Ketinggian awal (m)",
            value=5.0
        )

    with col2:

        st.subheader("Titik 2")

        v2 = st.number_input(
            "Kecepatan akhir (m/s)",
            min_value=0.0,
            value=4.0
        )

        h2 = st.number_input(
            "Ketinggian akhir (m)",
            value=3.0
        )

        st.latex(
            r"P+\frac{1}{2}\rho v^2+\rho gh=C"
        )

    p2 = (
        p1
        + 0.5 * rho * (v1**2 - v2**2)
        + rho * g * (h1 - h2)
    )

    st.divider()

    st.subheader("Visualisasi Eksperimen")

    # Diameter disesuaikan dengan kontinuitas
    d1_visual = 10.0

    if v2 > 0:
        d2_visual = d1_visual * math.sqrt(v1 / v2)
    else:
        d2_visual = d1_visual

    d2_visual = max(0.1, min(d2_visual, 30.0))

    animasi = animasi_pipa(
        d1_visual,
        d2_visual,
        v1,
        v2,
        "Aliran Fluida pada Dua Titik"
    )

    st.image(
        animasi,
        caption="Ilustrasi aliran pada dua titik pengamatan",
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Tekanan titik 1",
        f"{p1:.2f} Pa"
    )

    col2.metric(
        "Tekanan titik 2",
        f"{p2:.2f} Pa"
    )

    if p2 < 0:

        st.warning(
            "Tekanan hasil negatif. Periksa kembali "
            "input dan asumsi model."
        )

    else:

        st.success(
            "Perhitungan Bernoulli berhasil."
        )

    with st.expander("Lihat proses perhitungan"):

        st.write(
            "P2 = P1 + ½ρ(v1² − v2²) "
            "+ ρg(h1 − h2)"
        )

        st.write(
            f"P2 = {p1} + ½({rho})"
            f"({v1}² − {v2}²) "
            f"+ ({rho})({g})({h1} − {h2})"
        )

        st.write(f"P2 = {p2:.2f} Pa")

    st.info(
        "Perhitungan menggunakan asumsi fluida ideal "
        "dan aliran tunak. Visualisasi pipa merupakan "
        "ilustrasi hubungan kecepatan dan penampang."
    )

elif menu == "Hukum Torricelli":

    st.header("04 | Hukum Torricelli")

    st.write(
        "Amati kecepatan air yang keluar "
        "dari lubang pada dinding tangki."
    )

    col1, col2 = st.columns(2)

    with col1:

        h = st.number_input(
            "Ketinggian air dari lubang (m)",
            min_value=0.1,
            max_value=7.0,
            value=5.0
        )

        diameter = st.number_input(
            "Diameter lubang (cm)",
            min_value=0.1,
            value=2.0
        )

    with col2:

        st.latex(r"v=\sqrt{2gh}")

        st.write("Keterangan:")
        st.write("- v = Kecepatan keluar (m/s)")
        st.write("- g = Gravitasi (m/s²)")
        st.write("- h = Ketinggian air (m)")

    v = math.sqrt(2 * g * h)

    diameter_m = diameter / 100

    luas = math.pi * diameter_m**2 / 4

    Q = luas * v

    st.divider()

    st.subheader("Visualisasi Pancaran Air")

    animasi = animasi_tangki(h, v)

    st.image(
        animasi,
        caption="Animasi pancaran air dari lubang tangki",
        use_container_width=True
    )

    col1, col2 = st.columns(2)

    col1.metric(
        "Kecepatan air keluar",
        f"{v:.2f} m/s"
    )

    col2.metric(
        "Debit air keluar",
        f"{Q:.5f} m³/s"
    )

    with st.expander("Lihat proses perhitungan"):

        st.write(
            f"v = √(2 × {g} × {h})"
        )

        st.write(
            f"v = {v:.2f} m/s"
        )

        st.write(
            f"A = π × ({diameter_m:.3f})² / 4"
        )

        st.write(
            f"Q = A × v = {Q:.5f} m³/s"
        )

    st.info(
        "Model menggunakan asumsi tangki terbuka, "
        "fluida ideal, dan ukuran lubang jauh lebih "
        "kecil daripada luas penampang tangki."
    )

st.divider()

st.markdown("""
<div style="text-align:center; padding:15px;">
    <h3 style="color:#087EAB;">💧 FLUIDSIM</h3>
    <p style="color:#668096;">
        Virtual Physics Laboratory |
        Interactive Fluid Dynamics
    </p>
    <small style="color:#668096;">
        Media Pembelajaran Fisika Berbasis Python
    </small>
</div>
""", unsafe_allow_html=True)