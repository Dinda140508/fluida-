import streamlit as st
import matplotlib.pyplot as plt
import math

st.set_page_config(
    page_title="FLUIDSIM",
    page_icon="💧",
    layout="wide")

st.title("💧 FLUIDSIM")
st.subheader("Simulasi Interaktif Fluida Dinamis")

st.write(
    "Pelajari konsep fluida dinamis melalui "
    "perhitungan dan visualisasi interaktif.")

g = 9.81
rho_air = 1000

def gambar_pipa(d1, d2):
    fig, ax = plt.subplots(figsize=(9, 3))

    x = [0, 1, 2, 3, 4]

    batas_atas = [
        d1 / 2, d1 / 2, d2 / 2,
        d2 / 2, d2 / 2
    ]

    batas_bawah = [
        -d1 / 2, -d1 / 2, -d2 / 2,
        -d2 / 2, -d2 / 2
    ]

    ax.fill_between(
        x, batas_bawah, batas_atas,
        alpha=0.3
    )

    ax.plot(x, batas_atas)
    ax.plot(x, batas_bawah)

    ax.annotate(
        "Aliran fluida",
        xy=(3.5, 0),
        xytext=(1.5, 0),
        arrowprops=dict(arrowstyle="->")
    )

    ax.set_title("Visualisasi Aliran dalam Pipa")
    ax.set_xlabel("Panjang Pipa")
    ax.set_ylabel("Diameter relatif")
    ax.grid()

    st.pyplot(fig)
    plt.close(fig)

menu = st.sidebar.selectbox(
    "Pilih Simulasi",
    [
        "Debit Fluida",
        "Persamaan Kontinuitas",
        "Hukum Bernoulli",
        "Hukum Torricelli"
    ]
)

st.sidebar.info(
    "FLUIDSIM - Media Pembelajaran "
    "Fluida Dinamis"
)

if menu == "Debit Fluida":

    st.header("1. Simulasi Debit Fluida")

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

    if st.button("Hitung Debit"):

        diameter_m = diameter / 100

        luas = math.pi * diameter_m**2 / 4

        debit = luas * kecepatan

        st.success("Perhitungan berhasil!")

        st.metric(
            "Luas Penampang",
            f"{luas:.5f} m²"
        )

        st.metric(
            "Debit Fluida",
            f"{debit:.5f} m³/s"
        )

        st.write("Rumus yang digunakan:")

        st.latex(r"Q=A \times v")

        st.write(
            f"Q = {luas:.5f} × {kecepatan:.2f}"
        )

        st.write(
            f"Debit = {debit:.5f} m³/s"
        )

elif menu == "Persamaan Kontinuitas":

    st.header("2. Simulasi Persamaan Kontinuitas")

    col1, col2 = st.columns(2)

    with col1:

        d1 = st.number_input(
            "Diameter pipa 1 (cm)",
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
            "Diameter pipa 2 (cm)",
            min_value=0.1,
            value=5.0
        )

    if st.button("Jalankan Simulasi Kontinuitas"):

        A1 = math.pi * (d1 / 100)**2 / 4

        A2 = math.pi * (d2 / 100)**2 / 4

        v2 = (A1 * v1) / A2

        Q = A1 * v1

        st.success("Simulasi berhasil!")

        gambar_pipa(d1, d2)

        st.metric(
            "Kecepatan akhir",
            f"{v2:.2f} m/s"
        )

        st.metric(
            "Debit fluida",
            f"{Q:.5f} m³/s"
        )

        st.latex(r"A_1v_1=A_2v_2")

        st.write(
            f"Kecepatan awal = {v1:.2f} m/s"
        )

        st.write(
            f"Kecepatan akhir = {v2:.2f} m/s"
        )

        if d2 < d1:
            st.info(
                "Pipa semakin sempit, "
                "kecepatan fluida meningkat."
            )

        elif d2 > d1:
            st.info(
                "Pipa semakin lebar, "
                "kecepatan fluida menurun."
            )

        else:
            st.info(
                "Diameter pipa sama, "
                "kecepatan fluida tetap."
            )

elif menu == "Hukum Bernoulli":

    st.header("3. Simulasi Hukum Bernoulli")

    rho = st.number_input(
        "Massa jenis fluida (kg/m³)",
        min_value=0.1,
        value=1000.0
    )

    st.subheader("Titik pertama")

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

    st.subheader("Titik kedua")

    v2 = st.number_input(
        "Kecepatan akhir (m/s)",
        min_value=0.0,
        value=4.0
    )

    h2 = st.number_input(
        "Ketinggian akhir (m)",
        value=3.0
    )

    if st.button("Hitung Bernoulli"):

        p2 = (
            p1
            + 0.5 * rho * (v1**2 - v2**2)
            + rho * g * (h1 - h2)
        )

        st.success("Perhitungan berhasil!")

        st.metric(
            "Tekanan titik kedua",
            f"{p2:.2f} Pa"
        )

        st.latex(
            r"P_1+\frac{1}{2}\rho v_1^2+\rho gh_1"
            r"=P_2+\frac{1}{2}\rho v_2^2+\rho gh_2"
        )

        st.write(
            f"Tekanan awal = {p1:.2f} Pa"
        )

        st.write(
            f"Tekanan akhir = {p2:.2f} Pa"
        )

        if p2 < 0:
            st.warning(
                "Hasil tekanan negatif. "
                "Periksa kembali nilai input dan asumsi model."
            )

elif menu == "Hukum Torricelli":

    st.header("4. Simulasi Hukum Torricelli")

    h = st.number_input(
        "Ketinggian air dari lubang (m)",
        min_value=0.1,
        value=5.0
    )

    diameter_lubang = st.number_input(
        "Diameter lubang (cm)",
        min_value=0.1,
        value=2.0
    )

    if st.button("Hitung Kecepatan Keluar"):

        v = math.sqrt(2 * g * h)

        diameter_m = diameter_lubang / 100

        luas = math.pi * diameter_m**2 / 4

        Q = luas * v

        st.success("Perhitungan berhasil!")

        st.metric(
            "Kecepatan air keluar",
            f"{v:.2f} m/s"
        )

        st.metric(
            "Debit air keluar",
            f"{Q:.5f} m³/s"
        )

        st.latex(r"v=\sqrt{2gh}")

        st.write(
            f"v = √(2 × {g} × {h})"
        )

        st.write(
            f"Kecepatan = {v:.2f} m/s"
        )

        fig, ax = plt.subplots(figsize=(6, 4))

        ax.add_patch(
            plt.Rectangle(
                (1, 1), 3, 5,
                fill=False,
                linewidth=2
            )
        )

        ax.plot(
            [1, 4], [4, 4],
            linewidth=2
        )

        ax.annotate(
            "Air keluar",
            xy=(4.5, 1.3),
            xytext=(5.5, 2),
            arrowprops=dict(arrowstyle="->")
        )

        ax.annotate(
            "",
            xy=(2, 1),
            xytext=(2, 4),
            arrowprops=dict(arrowstyle="<->")
        )

        ax.text(2.2, 2.5, f"h = {h} m")

        ax.set_title("Ilustrasi Tangki Air")
        ax.set_xlim(0, 7)
        ax.set_ylim(0, 7)
        ax.set_aspect("equal")

        st.pyplot(fig)
        plt.close(fig)

st.divider()

st.caption(
    "FLUIDSIM | Simulasi Pembelajaran "
    "Fluida Dinamis Berbasis Python"
)