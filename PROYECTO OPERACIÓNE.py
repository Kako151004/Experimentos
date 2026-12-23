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
  st.sidebar.markdown("---")
  Filtracion_base = st.sidebar.selectbox("Selecciona tipo de filtración", st.session_state.TipodeFiltración)
  if Filtracion_base == "Presión Constante":
    st.sidebar.header("Ingreso de datos")
    presion_psi = st.sidebar.number_input("Presión de operación", value = 15.0, format = "%.2f")
