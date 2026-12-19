import streamlit as st
import csv
import os
import urllib.parse
from datetime import datetime
from zoneinfo import ZoneInfo
from google import genai

# Zona horaria oficial de Chile
ZONA_CL = ZoneInfo("America/Santiago")

# 1. CONEXIÓN CON LA IA
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# 2. CONFIGURACIÓN DE LA PÁGINA WEB
st.set_page_config(page_title="Clínica Dental Valle - Asistente IA", page_icon="🦷", layout="centered")
st.title("🦷 Clínica Dental Valle")
st.subheader("Asistente Virtual con Inteligencia Artificial 24/7")

# 3. ENTRENAMIENTO DEL NEGOCIO + TU FIRMA DE CREADOR
instrucciones_negocio = """
Eres el asistente virtual de 'Clínica Dental Valle' en Chile.
Responde corto, amable, natural y directo (como por WhatsApp).
Datos del negocio:
- Horario: Lunes a Viernes de 9:00 a 19:00 hrs. Sábados de 9:00 a 14:00 hrs.
- Dirección: Av. Ignacio Silva 450, Illapel.
- Servicios y precios: Limpieza dental ($35.000 CLP), Blanqueamiento ($80.000 CLP), Urgencia dental ($25.000 CLP), Evaluación gratuita.
- Si el cliente quiere agendar una hora, dile que use la pestaña 'Agendar Hora' que está más abajo.
- Si el cliente quiere cancelar o avisar que no puede ir, dile que use la pestaña 'Cancelar / Liberar Hora' más abajo (se permite cancelar con un mínimo de 30 minutos de anticipación).
- Si alguien te pregunta quién te creó, desarrolló o programó, responde con orgullo: "Fui creado y programado por Bastián, especialista en asistentes con Inteligencia Artificial para negocios. Si quieres uno igual para tu empresa, escríbele al +56 9 3730 5130".
"""

if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {"rol": "assistant", "texto": "¡Hola! Soy el asistente con IA de Clínica Dental Valle. Toca un botón rápido o escríbeme lo que necesites sobre precios, horarios o urgencias."}
    ]

# Botones de preguntas rápidas
st.write("**Consultas rápidas:**")
col1, col2, col3 = st.columns(3)
pregunta_boton = None
if col1.button("💰 Ver precios", use_container_width=True):
    pregunta_boton = "¿Cuáles son los precios de sus servicios?"
if col2.button("🕒 Horarios y lugar", use_container_width=True):
    pregunta_boton = "¿Dónde están ubicados y qué horarios atienden?"
if col3.button("🚨 Urgencia dental", use_container_width=True):
    pregunta_boton = "Tengo un dolor de muela urgente, ¿qué hago y cuánto sale?"

for msg in st.session_state.mensajes:
    with st.chat_message(msg["rol"]):
        st.write(msg["texto"])

pregunta_escrita = st.chat_input("Escribe tu consulta aquí...")
pregunta = pregunta_boton if pregunta_boton else pregunta_escrita

if pregunta:
    st.session_state.mensajes.append({"rol": "user", "texto": pregunta})
    with st.chat_message("user"):
        st.write(pregunta)

    historial = ""
    for m in st.session_state.mensajes:
        historial += f"{m['rol']}: {m['texto']}\n"

    try:
        respuesta_ia = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"{instrucciones_negocio}\n\nConversación hasta ahora:\n{historial}\nResponde al último mensaje del user:"
        )
        texto_respuesta = respuesta_ia.text
    except Exception:
        try:
            respuesta_ia = client.models.generate_content(
                model="gemini-2.5-flash-lite",
                contents=f"{instrucciones_negocio}\n\nConversación hasta ahora:\n{historial}\nResponde al último mensaje del user:"
            )
            texto_respuesta = respuesta_ia.text
        except Exception as e2:
            texto_respuesta = f"Disculpa, ocurrió un detalle técnico: {e2}"

    st.session_state.mensajes.append({"rol": "assistant", "texto": texto_respuesta})
    with st.chat_message("assistant"):
        st.write(texto_respuesta)
    if pregunta_boton:
        st.rerun()

# Pestañas para Agendar o Cancelar con 30 minutos de anticipación
st.divider()
tab_agendar, tab_cancelar = st.tabs(["📅 Agendar Hora", "❌ Cancelar / Liberar Hora"])

with tab_agendar:
    with st.form("form_cita", clear_on_submit=True):
        nombre = st.text_input("Nombre completo")
        telefono = st.text_input("Número de WhatsApp (ej. +56912345678)")
        servicio = st.selectbox("Servicio", ["Limpieza Dental ($35.000)", "Blanqueamiento ($80.000)", "Urgencia Dental ($25.000)", "Evaluación Gratuita"])
        fecha_cita = st.date_input("Elige el día de tu cita", format="DD/MM/YYYY")
        hora_cita = st.selectbox("Elige la hora", ["09:00", "10:00", "11:00", "12:00", "15:00", "16:00", "17:00", "18:00"])
        enviar = st.form_submit_button("Confirmar Reserva")

        if enviar:
            if nombre and telefono:
                dia_str = fecha_cita.strftime("%d/%m/%Y")
                hora_ocupada = False

                if os.path.exists("clientes.csv"):
                    with open("clientes.csv", mode="r", encoding="utf-8") as archivo:
                        lector = csv.reader(archivo)
                        for fila in lector:
                            if len(fila) >= 6 and fila[4] == dia_str and fila[5] == hora_cita:
                                hora_ocupada = True
                                break

                if hora_ocupada:
                    st.error(f"⚠️ El horario del {dia_str} a las {hora_cita} hrs ya está reservado. Por favor elige otra hora.")
                else:
                    registro = datetime.now(ZONA_CL).strftime("%d/%m/%Y %H:%M")
                    with open("clientes.csv", mode="a", newline="", encoding="utf-8") as archivo:
                        escritor = csv.writer(archivo)
                        escritor.writerow([registro, nombre, telefono.strip(), servicio, dia_str, hora_cita])
                    st.success(f"¡Listo {nombre}! Tu hora para {servicio} quedó agendada para el {dia_str} a las {hora_cita} hrs.")

                    mensaje_wsp = f"Hola, acabo de agendar una hora:\n• Nombre: {nombre}\n• Servicio: {servicio}\n• Día y hora: {dia_str} a las {hora_cita} hrs"
                    whatsapp_num = "56937305130"
                    link_wsp = "https://wa.me" + whatsapp_num + "?text=" + urllib.parse.quote(mensaje_wsp)
                    st.link_button("📲 Enviar comprobante por WhatsApp", link_wsp)
            else:
                st.error("Por favor completa tu nombre y teléfono.")

with tab_cancelar:
    st.write("Si no podrás asistir, libera tu cupo con **al menos 30 minutos de anticipación** para que otra persona pueda tomar esa hora:")
    with st.form("form_cancelar", clear_on_submit=True):
        tel_buscar = st.text_input("Ingresa el mismo WhatsApp con el que agendaste (ej. +56912345678)")
        btn_cancelar = st.form_submit_button("Cancelar mi hora")

        if btn_cancelar:
            if not tel_buscar.strip():
                st.error("Por favor escribe tu número de WhatsApp.")
            elif not os.path.exists("clientes.csv"):
                st.warning("No hay reservas activas en el sistema.")
            else:
                ahora_cl = datetime.now(ZONA_CL)
                filas_actualizadas = []
                cita_cancelada = None
                error_tiempo = False

                with open("clientes.csv", mode="r", encoding="utf-8") as archivo:
                    lector = csv.reader(archivo)
                    for fila in lector:
                        if len(fila) >= 6 and fila[2].strip() == tel_buscar.strip() and cita_cancelada is None and not error_tiempo:
                            fecha_hora_cita = datetime.strptime(f"{fila[4]} {fila[5]}", "%d/%m/%Y %H:%M").replace(tzinfo=ZONA_CL)
                            minutos_restantes = (fecha_hora_cita - ahora_cl).total_seconds() / 60

                            if minutos_restantes >= 30:
                                cita_cancelada = fila
                                continue
                            else:
                                error_tiempo = True
                                filas_actualizadas.append(fila)
                        else:
                            filas_actualizadas.append(fila)

                if cita_cancelada:
                    with open("clientes.csv", mode="w", newline="", encoding="utf-8") as archivo:
                        escritor = csv.writer(archivo)
                        escritor.writerows(filas_actualizadas)
                    st.success(f"✅ Tu cita del **{cita_cancelada[4]} a las {cita_cancelada[5]} hrs** fue cancelada y el cupo quedó libre para otra persona.")
                    aviso_wsp = f"Hola, aviso con anticipación que cancelé mi hora del {cita_cancelada[4]} a las {cita_cancelada[5]} hrs ({cita_cancelada[1]}) para liberar el cupo."
                    whatsapp_num = "56937305130"
                    link_aviso = "https://wa.me" + whatsapp_num + "?text=" + urllib.parse.quote(aviso_wsp)
                    st.link_button("📲 Avisar cancelación por WhatsApp", link_aviso)
                elif error_tiempo:
                    st.error("⏳ No se puede cancelar por aquí porque faltan menos de 30 minutos para tu hora (o la cita ya pasó). Comunícate directo por WhatsApp con el local.")
                else:
                    st.warning("No encontramos ninguna reserva activa con ese número de WhatsApp.")

# Tu firma discreta al pie de página
st.divider()
st.caption("⚡ Asistente con Inteligencia Artificial desarrollado por **Bastián** | [Cotiza uno para tu negocio por WhatsApp](https://wa.me)")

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
