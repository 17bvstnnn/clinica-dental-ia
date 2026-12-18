import streamlit as st
import csv
import os
import urllib.parse
from datetime import datetime
from google import genai

# 1. CONEXIÓN CON LA IA
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# 2. CONFIGURACIÓN DE LA PÁGINA WEB
st.set_page_config(page_title="Clínica Dental Valle - Asistente IA", page_icon="🦷", layout="centered")
st.title("🦷 Clínica Dental Valle")
st.subheader("Asistente Virtual con Inteligencia Artificial 24/7")

# 3. ENTRENAMIENTO DEL NEGOCIO
instrucciones_negocio = """
Eres el asistente virtual de 'Clínica Dental Valle' en Illapel.
Responde corto, amable, natural y directo (como por WhatsApp).
Datos del negocio:
- Horario: Lunes a Viernes de 9:00 a 19:00 hrs. Sábados de 9:00 a 14:00 hrs.
- Dirección: Av. Ignacio Silva 450, Illapel.
- Servicios y precios: Limpieza dental ($35.000 CLP), Blanqueamiento ($80.000 CLP), Urgencia dental ($25.000 CLP), Evaluación gratuita.
- Si el cliente quiere agendar una hora, dile que complete el formulario que aparece justo debajo del chat eligiendo día y hora para reservar su cupo al instante.
"""

if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {"rol": "assistant", "texto": "¡Hola! Soy el asistente con IA de Clínica Dental Valle. Pregúntame lo que necesites sobre tratamientos, precios, horarios o urgencias."}
    ]

for msg in st.session_state.mensajes:
    with st.chat_message(msg["rol"]):
        st.write(msg["texto"])

pregunta = st.chat_input("Escribe tu consulta aquí...")

if pregunta:
    st.session_state.mensajes.append({"rol": "user", "texto": pregunta})
    with st.chat_message("user"):
        st.write(pregunta)

    historial = ""
    for m in st.session_state.mensajes:
        historial += f"{m['rol']}: {m['texto']}\n"

    try:
        respuesta_ia = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"{instrucciones_negocio}\n\nConversación hasta ahora:\n{historial}\nResponde al último mensaje del user:"
        )
        texto_respuesta = respuesta_ia.text
    except Exception:
        try:
            respuesta_ia = client.models.generate_content(
                model="gemini-3.8-flash",
                contents=f"{instrucciones_negocio}\n\nConversación hasta ahora:\n{historial}\nResponde al último mensaje del user:"
            )
            texto_respuesta = respuesta_ia.text
        except Exception:
            texto_respuesta = "Disculpa, nuestro sistema está recibiendo muchas consultas en este segundo. ¿Me puedes repetir tu pregunta por favor?"

    st.session_state.mensajes.append({"rol": "assistant", "texto": texto_respuesta})
    with st.chat_message("assistant"):
        st.write(texto_respuesta)

# Formulario visual con fecha, hora y aviso directo a WhatsApp
st.divider()
st.subheader("📅 Agendar Hora Directa")
with st.form("form_cita", clear_on_submit=True):
    nombre = st.text_input("Nombre completo")
    telefono = st.text_input("Número de WhatsApp (ej. +56912345678)")
    servicio = st.selectbox("Servicio", ["Limpieza Dental ($35.000)", "Blanqueamiento ($80.000)", "Urgencia Dental ($25.000)", "Evaluación Gratuita"])
    fecha_cita = st.date_input("Elige el día de tu cita", format="DD/MM/YYYY")
    hora_cita = st.selectbox("Elige la hora", ["09:00", "10:00", "11:00", "12:00", "15:00", "16:00", "17:00", "18:00"])
    enviar = st.form_submit_button("Confirmar Reserva")

    if enviar:
        if nombre and telefono:
            registro = datetime.now().strftime("%d/%m/%Y %H:%M")
            dia_str = fecha_cita.strftime("%d/%m/%Y")
            with open("clientes.csv", mode="a", newline="", encoding="utf-8") as archivo:
                escritor = csv.writer(archivo)
                escritor.writerow([registro, nombre, telefono, servicio, dia_str, hora_cita])
            st.success(f"¡Listo {nombre}! Tu hora para {servicio} quedó agendada para el {dia_str} a las {hora_cita} hrs.")
            
            # Botón directo a WhatsApp del negocio (cambia 56912345678 por el número real del cliente)
            mensaje_wsp = f"Hola, acabo de agendar una hora:\n• Nombre: {nombre}\n• Servicio: {servicio}\n• Día y hora: {dia_str} a las {hora_cita} hrs"
            link_wsp = f"https://wa.me/56937385138?text={urllib.parse.quote(mensaje_wsp)}"
            st.link_button("📲 Enviar comprobante por WhatsApp", link_wsp)
        else:
            st.error("Por favor completa tu nombre y teléfono.")

# Panel privado del dueño
with st.sidebar:
    st.header("🔒 Acceso Dueño")
    clave = st.text_input("Contraseña", type="password")
    if clave == "1234":
        st.success("Panel desbloqueado")
        if os.path.exists("clientes.csv"):
            with open("clientes.csv", "r", encoding="utf-8") as f:
                datos_csv = f.read()
            st.text_area("Clientes Agendados:", datos_csv, height=200)
            st.download_button("📥 Descargar Excel (CSV)", datos_csv, file_name="clientes_clinica.csv")
        else:
            st.info("Aún no hay citas registradas.")
