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
if "ListadeOperaciones" not in st,session_state:
  st.session_state.ListadeOperaciones = ["Filtración","Extracción","Separación por membranas", "Liofilización", "Evaporación"]
#Barra lateral
st.sidebar.header("Tipo de operación")
operación_base = st.sidebar.selectbox("Selecciona la operación", st.session_state.ListadeOperaciones)
