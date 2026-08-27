import os
import streamlit as st
import pandas as pd
from pydantic import BaseModel
from openai import OpenAI

# 1. Definición del esquema estructurado para la lista de precios
class ItemPrecio(BaseModel):
    producto: str
    categoria: str
    precio: float
    moneda: str
    descripcion: str

class ListaPrecios(BaseModel):
    items: list[ItemPrecio]

# 2. Configuración de la página en Streamlit
st.set_page_config(page_title="Generador de Lista de Precios", layout="wide")
st.title("🏷️ Generador de Lista de Precios con OpenAI")

# Configuración de la API Key en la barra lateral
st.sidebar.header("Configuración")
api_key = st.sidebar.text_input("Ingresa tu OpenAI API Key", type="password")

# 3. Interfaz de usuario para ingresar el prompt
prompt_usuario = st.text_area(
    "Describe los productos o el negocio para generar la lista de precios:",
    placeholder="Ejemplo: Genera una lista de precios para una cafetería de especialidad con cafés, tés y repostería en USD.",
    height=100
)

# 4. Procesamiento al hacer clic en el botón
if st.button("Generar Lista de Precios", type="primary"):
    if not api_key:
        st.error("Por favor, ingresa tu API Key de OpenAI en la barra lateral.")
    elif not prompt_usuario.strip():
        st.warning("Por favor, ingresa una descripción para generar la lista.")
    else:
        try:
            client = OpenAI(api_key=api_key)

            with st.spinner("Procesando consulta con OpenAI..."):
                # Llamada a la API usando Structured Outputs
                response = client.beta.chat.completions.parse(
                    model="gpt-4o-mini",
                    messages=[
                        {
                            "role": "system",
                            "content": "Eres un asistente experto en negocios y gestión de inventario. Tu tarea es generar una lista de precios estructurada y coherente basada en la solicitud del usuario."
                        },
                        {"role": "user", "content": prompt_usuario}
                    ],
                    response_format=ListaPrecios,
                )

                # Extraer la respuesta estructurada
                resultado = response.choices[0].message.parsed
                
                # Convertir la lista de objetos Pydantic a un DataFrame de Pandas
                datos = [item.model_dump() for item in resultado.items]
                df = pd.DataFrame(datos)

            # 5. Visualización de los datos en la app
            st.success("¡Lista de precios generada con éxito!")
            
            # Formatear columnas para visualización
            df.columns = ["Producto", "Categoría", "Precio", "Moneda", "Descripción"]
            
            st.subheader("Lista de Precios")
            st.dataframe(df, use_container_width=True)

            # Opción para descargar la lista en formato CSV
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Descargar como CSV",
                data=csv,
                file_name="lista_de_precios.csv",
                mime="text/csv",
            )

        except Exception as e:
            st.error(f"Ocurrió un error al procesar la solicitud: {e}")