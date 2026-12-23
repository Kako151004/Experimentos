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
if "TipodeFiltración" not in st.session_state:
  st.session_state.TipodeFiltración = ["Presión Constante" , "Velocidad Constante"]

#Barra lateral
st.sidebar.header("Tipo de operación")
operación_base = st.sidebar.selectbox("Selecciona la operación", st.session_state.ListadeOperaciones)
if operación_base == "Filtración":
  Filtracion_base = st.sidebar.selectbox("Selecciona tipo de filtración", st.session_state.TipodeFiltración)
  if Filtracion_base == "Presión Constante":
    st.sidebar.header("Ingreso de datos")
    presion_psi = st.sidebar.number_input("Presión de operación (psi)", value = 15.0, format = "%.2f")
    input_tiempo = st.sidebar.text_area("Tiempos (s) (separados por espacios)","0 30 60 90 120 150")
    input_peso = st.sidebar.text_area("Peso (kg) (separados por espacios)", "0 0.1 0.25 0.4 0.6 0.85")
    densidad = st.sidebar.number_input("Área de filtración ($m^2$)", value = 0.050000, format = "%.6f", step=0.01)
    viscosidad = st.sidebar.number_input("Viscosidad del fluido (Pa*s)" , value = 0.001000, format = "%-6f", step =0.0001)
    masa_seca = st.sidebar.number_input("Masa de filtrado seco (g)", value=50.00, format="%.4f")
    masa_humeda = st.sidebar.number_input("Masa de filtrado humado (g)", value =65.00, format="%.4f")


