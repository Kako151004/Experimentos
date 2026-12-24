import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import linregress
import streamlit as st

# Configuración inicial
st.set_page_config(page_title="Proyecto de operaciones unitarias")
st.title("Proyecto de operaciones unitarias")
st.write(
    "Hola, este proyecto es para los laboratorios de operaciones unitarias, "
    "abarcando principalmente los temas de: Filtración, Extracción, "
    "Separación por membranas, Liofilización y Evaporación."
)

# Estado de sesión
if "ListadeOperaciones" not in st.session_state:
    st.session_state.ListadeOperaciones = [
        "Filtración",
        "Extracción",
        "Separación por membranas",
        "Liofilización",
        "Evaporación",
    ]
if "TipodeFiltración" not in st.session_state:
    st.session_state.TipodeFiltración = [
        "Presión Constante",
        "Velocidad Constante",
    ]
if "HistorialFiltración" not in st.session_state:
    st.session_state.HistorialFiltración = []

# Barra lateral
st.sidebar.header("Tipo de operación")
operacion_base = st.sidebar.selectbox(
    "Selecciona la operación", st.session_state.ListadeOperaciones
)

if operacion_base == "Filtración":
    filtracion_base = st.sidebar.selectbox(
        "Selecciona tipo de filtración", st.session_state.TipodeFiltración
    )

    if filtracion_base == "Presión Constante":
        st.sidebar.header("Ingreso de datos")
        presion_psi = st.sidebar.number_input(
            "Presión de operación (psi)", value=15.0, format="%.2f"
        )
        input_tiempo = st.sidebar.text_area(
            "Tiempos (s) (separados por espacios)", "0 30 60 90 120 150"
        )
        input_peso = st.sidebar.text_area(
            "Peso (kg) (separados por espacios)", "0 0.30 0.50 0.65 0.77 0.87"
        )
        area = st.sidebar.number_input(
            "Área de filtración (m²)", value=0.050000, format="%.6f", step=0.01
        )
        densidad = st.sidebar.number_input(
            "Densidad (kg/m³)", value=1000.00, format="%.2f"
        )
        viscosidad = st.sidebar.number_input(
            "Viscosidad del fluido (Pa·s)", value=0.001000, format="%.6f", step=0.0001
        )
        masa_seca = st.sidebar.number_input(
            "Masa de filtrado seco (g)", value=50.00, format="%.4f"
        )
        masa_humeda = st.sidebar.number_input(
            "Masa de filtrado húmedo (g)", value=65.00, format="%.4f"
        )

        col_btn1, col_btn2 = st.sidebar.columns(2)
        guardar_corrida = col_btn1.button("Guardar corrida de filtración")
        limpiar_historial = col_btn2.button("Limpiar corridas de filtración")

        if limpiar_historial:
            st.session_state.HistorialFiltración = []
            st.sidebar.success("Historial reiniciado.")

        mensaje_guardado = None

        if guardar_corrida:
            try:
                tiempo = np.array([float(x) for x in input_tiempo.split()], dtype=float)
                peso = np.array([float(x) for x in input_peso.split()], dtype=float)

                if len(tiempo) != len(peso):
                    st.sidebar.error("La cantidad de valores de tiempo y peso debe ser la misma.")
                elif len(tiempo) <= 1:
                    st.sidebar.warning("Ingresa al menos dos puntos.")
                elif densidad <= 0 or area <= 0 or viscosidad <= 0 or masa_seca <= 0:
                    st.sidebar.error("Área, densidad, viscosidad y masa seca deben ser mayores que 0.")
                else:
                    volumen = peso / densidad
                    volumen_final = volumen[-1]

                    if volumen_final <= 0 or tiempo[-1] <= 0:
                        st.sidebar.error("El volumen final y el tiempo final deben ser mayores que 0.")
                    else:
                        masa_seca_kg = masa_seca / 1000.0
                        concentracion = masa_seca_kg / volumen_final

                        mask = (volumen > 0) & (tiempo > 0)
                        if np.sum(mask) < 2:
                            st.sidebar.warning(
                                "Necesitas al menos 2 puntos con tiempo y volumen > 0 para la regresión."
                            )
                        else:
                            t_reg = tiempo[mask]
                            v_reg = volumen[mask]
                            va_reg = v_reg / area
                            tav_reg = (t_reg * area) / v_reg

                            va = volumen / area
                            tav = np.where(volumen > 0, (tiempo * area) / volumen, np.nan)

                            m, b = np.polyfit(va_reg, tav_reg, 1)
                            tava_ajuste = m * va_reg + b

                            regresion = linregress(va_reg, tav_reg)
                            r2 = regresion.rvalue**2

                            pa = presion_psi * 6894.757
                            alpha = (2 * m * pa) / (concentracion * viscosidad)
                            rm = (b * pa) / viscosidad

                            var_vol = volumen[-1] - volumen[0]
                            var_tiempo = tiempo[-1] - tiempo[0]
                            caudal_experimental = var_vol / var_tiempo if var_tiempo > 0 else 0.0
                            flux = caudal_experimental / area
                            productividad = volumen[-1] / (area * tiempo[-1])
                            relacion_masas = masa_humeda / masa_seca

                            st.session_state.HistorialFiltración.append({
                                "Tiempo": tiempo,
                                "Volumen": volumen,
                                "Presión": np.full_like(tiempo, presion_psi),
                                "PresiónA": pa,
                                "VA": va,
                                "VA_reg": va_reg,
                                "TAV": tav,
                                "Pendiente": m,
                                "Intercepto": b,
                                "R": r2,
                                "Ajuste": tava_ajuste,
                                "Alpha": alpha,
                                "RM": rm,
                                "Concentración": concentracion,
                                "CaudalExperimental": caudal_experimental,
                                "Flux": flux,
                                "Productividad": productividad,
                                "RelaciondeMasas": relacion_masas,
                            })
                            mensaje_guardado = f"Corrida a {presion_psi:.2f} psi guardada."
            except Exception as e:
                st.sidebar.error(f"Error procesando datos: {e}")

        # Mensaje final de guardado exclusivo de Presión Constante
        if mensaje_guardado is not None:
            st.success(mensaje_guardado)

        historial_filtracion = st.session_state.HistorialFiltración

        if len(historial_filtracion) > 0:
            st.subheader(f"Resumen de corridas registradas ({len(historial_filtracion)} en total)")
            resumen_data = [
                {
                    "Presión (psi)": item["Presión"][0],
                    "Concentración (kg/m³)": f"{item['Concentración']:.2f}",
                    "Pendiente": f"{item['Pendiente']:.2f}",
                    "Intercepto": f"{item['Intercepto']:.2f}",
                    "R2": f"{item['R']:.4f}",
                    "Alpha (m/kg)": f"{item['Alpha']:.4e}",
                    "rm (m⁻¹)": f"{item['RM']:.4e}",
                }
                for item in historial_filtracion
            ]
            st.dataframe(resumen_data, use_container_width=True)

            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                "Curvas Básicas",
                "V/A vs tA/V",
                "Caudales y Flujos",
                "Alpha vs presión",
                "Compresibilidad",
            ])

            with tab1:
                col_g1, col_g2 = st.columns(2)
                with col_g1:
                    fig, ax = plt.subplots(figsize=(6, 4))
                    for item in historial_filtracion:
                        ax.plot(
                            item["Tiempo"],
                            item["Presión"],
                            marker="o",
                            label=f"{item['Presión'][0]} psi",
                        )
                    ax.set_title("Tiempo vs Presión")
                    ax.set_xlabel("Tiempo (s)")
                    ax.set_ylabel("Presión (psi)")
                    ax.legend()
                    ax.grid(True)
                    st.pyplot(fig)
                    plt.close(fig)

                with col_g2:
                    fig2, ax2 = plt.subplots(figsize=(6, 4))
                    for item in historial_filtracion:
                        ax2.plot(
                            item["Tiempo"],
                            item["Volumen"],
                            marker="o",
                            label=f"{item['Presión'][0]} psi",
                        )
                    ax2.set_title("Tiempo vs Volumen")
                    ax2.set_xlabel("Tiempo (s)")
                    ax2.set_ylabel("Volumen (m³)")
                    ax2.legend()
                    ax2.grid(True)
                    st.pyplot(fig2)
                    plt.close(fig2)

            with tab2:
                fig3, ax3 = plt.subplots(figsize=(8, 5))
                for item in historial_filtracion:
                    vp = item["Presión"][0]
                    va = np.asarray(item["VA"], dtype=float)
                    tav = np.asarray(item["TAV"], dtype=float)
                    ajuste = np.asarray(item["Ajuste"], dtype=float)

                    mask_exp = np.isfinite(va) & np.isfinite(tav)
                    ax3.plot(va[mask_exp], tav[mask_exp], marker="o", label=f"Exp {vp} psi")

                    if "VA_reg" in item and len(item["VA_reg"]) == len(ajuste):
                        va_fit = np.asarray(item["VA_reg"], dtype=float)
                    else:
                        va_fit = va[mask_exp][-len(ajuste):]
                    ax3.plot(va_fit, ajuste, linestyle="--", label=f"Ajuste {vp} psi")

                ax3.set_title("V/A vs (t*A)/V")
                ax3.set_xlabel("V/A (m)")
                ax3.set_ylabel("t*A/V (s/m)")
                ax3.legend()
                ax3.grid(True)
                st.pyplot(fig3)
                plt.close(fig3)

            with tab3:
                col_c1, col_c2 = st.columns(2)
                with col_c1:
                    fig4, ax4 = plt.subplots(figsize=(6, 4))
                    for item in historial_filtracion:
                        v, t, p = item["Volumen"], item["Tiempo"], item["Presión"][0]
                        vi, ti = np.diff(v), np.diff(t)
                        caudal_int = np.divide(vi, ti, out=np.zeros_like(vi), where=ti > 0)
                        t_medio = (t[1:] + t[:-1]) / 2
                        ax4.plot(t_medio, caudal_int, marker="o", label=f"{p} psi")
                    ax4.set_title("Caudal vs tiempo medio")
                    ax4.set_xlabel("Tiempo medio (s)")
                    ax4.set_ylabel("Caudal (m³/s)")
                    ax4.legend()
                    ax4.grid(True)
                    st.pyplot(fig4)
                    plt.close(fig4)

                with col_c2:
                    fig5, ax5 = plt.subplots(figsize=(6, 4))
                    for item in historial_filtracion:
                        v, t, p = item["Volumen"], item["Tiempo"], item["Presión"][0]
                        vi, ti = np.diff(v), np.diff(t)
                        caudal_int = np.divide(vi, ti, out=np.zeros_like(vi), where=ti > 0)
                        v_int = v[1:]
                        ax5.plot(v_int, caudal_int, marker="o", label=f"{p} psi")
                    ax5.set_title("Caudal vs Volumen acumulado")
                    ax5.set_xlabel("Volumen acumulado (m³)")
                    ax5.set_ylabel("Caudal (m³/s)")
                    ax5.legend()
                    ax5.grid(True)
                    st.pyplot(fig5)
                    plt.close(fig5)

            with tab4:
                p1 = np.array([item["PresiónA"] for item in historial_filtracion], dtype=float)
                a1 = np.array([item["Alpha"] for item in historial_filtracion], dtype=float)
                mask = np.isfinite(p1) & np.isfinite(a1)
                p1, a1 = p1[mask], a1[mask]

                if len(p1) == 0:
                    st.warning("No hay valores finitos de Presión y Alpha para graficar.")
                else:
                    orden = np.argsort(p1)
                    p1, a1 = p1[orden], a1[orden]

                    fig6, ax6 = plt.subplots(figsize=(8, 5))
                    ax6.plot(p1, a1, marker="o", color="purple", linewidth=2)
                    ax6.set_title(r"Resistencia específica de la torta ($\alpha$) vs presión")
                    ax6.set_xlabel("Presión (Pa)")
                    ax6.set_ylabel(r"$\alpha$ (m/kg)")
                    ax6.grid(True)
                    st.pyplot(fig6)
                    plt.close(fig6)

            with tab5:
                alpha_arr = np.array([item["Alpha"] for item in historial_filtracion], dtype=float)
                presion_arr = np.array([item["PresiónA"] for item in historial_filtracion], dtype=float)
                mask_comp = (
                    np.isfinite(alpha_arr)
                    & np.isfinite(presion_arr)
                    & (alpha_arr > 0)
                    & (presion_arr > 0)
                )
                alpha_ok = alpha_arr[mask_comp]
                presion_ok = presion_arr[mask_comp]

                if len(np.unique(presion_ok)) >= 2:
                    orden_comp = np.argsort(presion_ok)
                    presion_ok = presion_ok[orden_comp]
                    alpha_ok = alpha_ok[orden_comp]

                    l_alpha = np.log(alpha_ok)
                    l_presion = np.log(presion_ok)

                    s, intercepto_alpha = np.polyfit(l_presion, l_alpha, 1)
                    alpha_ajuste = s * l_presion + intercepto_alpha

                    st.success(f"Coeficiente de compresibilidad (s): **{s:.4f}**")
                    fig7, ax7 = plt.subplots(figsize=(8, 5))
                    ax7.plot(l_presion, alpha_ajuste, "r--", label=f"Ajuste lineal (s = {s:.2f})")
                    ax7.plot(l_presion, l_alpha, "bo", label="Datos experimentales (ln)")
                    ax7.set_title("ln(alpha) vs ln(Presión)")
                    ax7.set_xlabel("ln(Presión [Pa])")
                    ax7.set_ylabel("ln(alpha)")
                    ax7.legend()
                    ax7.grid(True)
                    st.pyplot(fig7)
                    plt.close(fig7)
                else:
                    st.info("Registra al menos 2 corridas válidas con α > 0 a presiones distintas.")
        else:
            st.info("Ingresa los datos en la barra lateral y haz clic en guardar corrida.")

    elif filtracion_base == "Velocidad Constante":
        st.info("Módulo de filtración a velocidad constante en construcción.")
else:
    st.info(f"Módulo de {operacion_base} en construcción.")
