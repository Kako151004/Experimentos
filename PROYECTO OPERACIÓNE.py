# Bibliotecas
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import linregress
import streamlit as st
import pandas as pd

# Introducción de la pagina
st.set_page_config(page_title="Proyecto de operaciones unitarias")
st.title("Proyecto de operaciónes unitarias")
st.write("Hola este proyecto es para los laboratorios de operaciones unitarias, abarcando principalmente los temas de: (Filtración, Extracción, Separación por membranas, Liofilización, Evaporación)")

#Historiales
if "ListadeOperaciones" not in st.session_state:
  st.session_state.ListadeOperaciones = ["Filtración","Extracción","Separación por membranas", "Liofilización", "Evaporación"]
#Filtración
if "TipodeFiltración" not in st.session_state:
  st.session_state.TipodeFiltración = ["Presión Constante" , "Velocidad Constante"]
if "HistorialFiltración" not in st.session_state:
  st.session_state.HistorialFiltración = []
#Barra lateral
st.sidebar.header("Tipo de operación")
operación_base = st.sidebar.selectbox("Selecciona la operación", st.session_state.ListadeOperaciones)
# Filtración
if operación_base == "Filtración":
  Filtracion_base = st.sidebar.selectbox("Selecciona tipo de filtración", st.session_state.TipodeFiltración)
  if Filtracion_base == "Presión Constante":
    st.sidebar.header("Ingreso de datos")
    presion_psi = st.sidebar.number_input("Presión de operación (psi)", value = 15.0, format = "%.2f")
    input_tiempo = st.sidebar.text_area("Tiempos (s) (separados por espacios)","0 30 60 90 120 150")
    input_peso = st.sidebar.text_area("Peso (kg) (separados por espacios)", "0 0.1 0.25 0.4 0.6 0.85")
    area = st.sidebar.number_input("Área de filtración ($m^2$)", value = 0.050000, format = "%.6f", step=0.01)
    densidad = st.sidebar.number_input("densidad ($kg/m^3$)", value = 1000.000, format="%.2f")
    viscosidad = st.sidebar.number_input("Viscosidad del fluido (Pa*s)" , value = 0.001000, format = "%.6f", step =0.0001)
    masa_seca = st.sidebar.number_input("Masa de filtrado seco (g)", value=50.00, format="%.4f")
    masa_humeda = st.sidebar.number_input("Masa de filtrado humado (g)", value =65.00, format="%.4f")
    col_btn1, col_btn2 = st.sidebar.columns(2)
    guardar_corrida = col_btn1.button("Guardar corrida de filtración")
    limpiar_historial = col_btn2.button("Limpiar corridas de filtración")
    if limpiar_historial:
      st.session_state.HistorialFiltración = []
      st.success("Historial reiniciado.")
    if guardar_corrida:
      try:
        tiempo = np.array([float(x) for x in input_tiempo.split()], dtype=float)
        peso = np.array([float(x) for x in input_peso.split()], dtype=float)

        if len(tiempo) != len(peso):
          st.error("La cantidad de valores de tiempo y peso deben ser los mismos.")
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

            # Filtrar puntos válidos (evita 0/0 en t=0, V=0)
            mask = (volumen > 0) & (tiempo > 0)
            if np.sum(mask) < 2:
              st.sidebar.warning("Necesitas al menos 2 puntos con tiempo y volumen > 0 para la regresión.")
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
              r = regresion.rvalue
              R = r**2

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
                  "TAV": tav,
                  "Pendiente": m,
                  "Intercepto": b,
                  "R": R,
                  "Ajuste": tava_ajuste,
                  "Alpha": alpha,
                  "RM": rm,
                  "Concentración": concentracion,
                  "CaudalExperimental": caudal_experimental,
                  "Flux": flux,
                  "Productividad": productividad,
                  "RelaciondeMasas": relacion_masas,
              })
              st.sidebar.success(f"Corrida a {presion_psi} psi guardada.")
      except Exception as e:
        st.sidebar.error(f"Error procesando datos: {e}")
    Historialfiltracion = st.session_state.HistorialFiltración
    if len(Historialfiltracion) > 0:
      st.subheader(f"Resumen de corridas registradas ({len(Historialfiltracion)} en total)")
      resumen_data=[]
      for item in Historialfiltracion:
        resumen_data.append({"Presión (psi)":item["Presión"][0],"Concentración ($kg/m^3$)": f"{item['Concentración']:.2f}",
                             "Pendiente":f"{item['Pendiente']:.2f}", "Intercepto" : f"{item['Intercepto']:.2f}", "R2": f"{item['R']:.4f}",
                             "Alpha (m/kg)": f"{item['Alpha']:.4e}", "rm (m^-1)": f"{item['RM']:.4e}",})
      st.dataframe(resumen_data, use_container_width = True)
