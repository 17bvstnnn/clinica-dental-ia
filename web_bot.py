import streamlit as st
import json
import os
import urllib.parse
from datetime import datetime, timedelta
from google import genai

st.set_page_config(page_title="Clínica Dental Valle — Asistente IA", page_icon="🦷", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://googleapis.com');

.stApp, [data-testid="stAppViewContainer"] {
    background: linear-gradient(180deg, #F0F7FF 0%, #FFFFFF 55%, #F8FAFC 100%) !important;
    color: #0F172A !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}

[data-testid="stSidebar"] {
    background: #0F172A !important;
    border-right: 2px solid #0284C7 !important;
}
[data-testid="stSidebar"] * { color: #F8FAFC !important; }

.clinic-hero {
    background: linear-gradient(135deg, #0F172A 0%, #0369A1 65%, #0284C7 100%);
    border-radius: 22px;
    padding: 2rem 2.2rem;
    color: #FFFFFF;
    margin-bottom: 1.4rem;
    box-shadow: 0 14px 35px rgba(2, 132, 199, 0.22);
    border-bottom: 4px solid #10B981;
}

.clinic-badge {
    display: inline-block;
    background: rgba(16, 185, 129, 0.2);
    border: 1px solid #34D399;
    color: #A7F3D0;
    font-size: 0.78rem;
    font-weight: 800;
    padding: 4px 14px;
    border-radius: 999px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.clinic-title {
    font-size: clamp(1.8rem, 4vw, 2.7rem);
    font-weight: 800;
    margin: 0 0 6px 0;
    letter-spacing: -0.02em;
}

.clinic-sub {
    font-size: 0.98rem;
    color: #E0F2FE;
    margin: 0;
    font-weight: 500;
}

.service-card {
    background: #FFFFFF;
    border: 1.5px solid #E2E8F0;
    border-top: 4px solid #0284C7;
    border-radius: 16px;
    padding: 16px;
    box-shadow: 0 8px 22px rgba(15, 23, 42, 0.05);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    margin-bottom: 12px;
}

.service-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 14px 28px rgba(2, 132, 199, 0.14);
}

.srv-name { font-weight: 800; font-size: 1rem; color: #0F172A; margin-bottom: 4px; }
.srv-price { font-weight: 800; font-size: 1.15rem; color: #0284C7; }
.srv-desc { font-size: 0.8rem; color: #64748B; margin-top: 4px; }

div.stButton > button {
    background: linear-gradient(90deg, #0284C7, #0369A1) !important;
    color: #FFFFFF !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 10px 16px !important;
    box-shadow: 0 4px 14px rgba(2, 132, 199, 0.25) !important;
    transition: all 0.2s ease !important;
}

div.stButton > button:hover {
    background: linear-gradient(90deg, #0369A1, #0F172A) !important;
    transform: translateY(-2px) !important;
}
</style>
""", unsafe_allow_html=True)

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
ARCHIVO_CITAS = "citas_clinica.json"
WHATSAPP_CLINICA = "569" + "37385138"

def cargar_citas():
    if os.path.exists(ARCHIVO_CITAS):
        with open(ARCHIVO_CITAS, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def guardar_citas(lista):
    with open(ARCHIVO_CITAS, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=2)

st.markdown("""
<div class="clinic-hero">
    <div class="clinic-badge">● ASISTENTE VIRTUAL EN LÍNEA 24/7</div>
    <h1 class="clinic-title">🦷 Clínica Dental Valle</h1>
    <p class="clinic-sub">Agenda tu hora en segundos, consulta aranceles o gestiona tus citas sin esperar al teléfono.</p>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown('<div class="service-card"><div class="srv-name">Evaluación + Diagnóstico</div><div class="srv-price">$15.000 CLP</div><div class="srv-desc">Revisión clínica completa y plan de tratamiento.</div></div>', unsafe_allow_html=True)
with c2:
    st.markdown('<div class="service-card"><div class="srv-name">Limpieza Ultrasónica</div><div class="srv-price">$35.000 CLP</div><div class="srv-desc">Destartraje y profilaxis dental profunda.</div></div>', unsafe_allow_html=True)
with c3:
    st.markdown('<div class="service-card"><div class="srv-name">Urgencia Dental</div><div class="srv-price">$25.000 CLP</div><div class="srv-desc">Alivio inmediato del dolor e infección.</div></div>', unsafe_allow_html=True)
with c4:
    st.markdown('<div class="service-card"><div class="srv-name">Blanqueamiento LED</div><div class="srv-price">$89.990 CLP</div><div class="srv-desc">Aclaramiento estético en sesión clínica.</div></div>', unsafe_allow_html=True)

citas = cargar_citas()
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {"role": "assistant", "content": "¡Hola! Bienvenido a **Clínica Dental Valle** 🦷. Puedo agendar tu hora al instante, revisar disponibilidad o cancelar una reserva. ¿Qué necesitas hoy?"}
    ]

col_chat, col_agenda = st.columns([2.2, 1.1])

with col_chat:
    st.markdown("### 💬 Asistente Virtual")
    b1, b2, b3, b4 = st.columns(4)
    prompt_rapido = None
    if b1.button("📅 Agendar hora", use_container_width=True):
        prompt_rapido = "Quiero agendar una hora dental"
    if b2.button("💰 Ver precios", use_container_width=True):
        prompt_rapido = "¿Cuáles son los precios de evaluación, limpieza y urgencia?"
    if b3.button("🕒 Horarios hoy", use_container_width=True):
        prompt_rapido = "¿Qué horarios tienen disponibles hoy y mañana?"
    if b4.button("❌ Cancelar cita", use_container_width=True):
        prompt_rapido = "Necesito cancelar o reprogramar mi cita"

    for msg in st.session_state.mensajes:
        avatar = "🦷" if msg["role"] == "assistant" else "👤"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    entrada_usuario = st.chat_input("Escribe tu consulta o elige un botón arriba...")
    texto_final = prompt_rapido or entrada_usuario

    if texto_final:
        st.session_state.mensajes.append({"role": "user", "content": texto_final})
        with st.chat_message("user", avatar="👤"):
            st.markdown(texto_final)

        ahora_chile = datetime.now().strftime("%Y-%m-%d %H:%M")
        horas_ocupadas = "\n".join([f"- {c['fecha']} {c['hora']} ({c['paciente']} - {c['servicio']})" for c in citas]) or "Ninguna todavía."

        instrucciones = f"""
Eres la recepcionista virtual estrella de Clínica Dental Valle en Chile (ubicación: Illapel / atención personalizada).
Fecha y hora actual en Chile: {ahora_chile}.
Servicios y precios:
- Evaluación + Diagnóstico: $15.000 CLP
- Limpieza Ultrasónica: $35.000 CLP
- Urgencia Dental: $25.000 CLP
- Blanqueamiento LED: $89.990 CLP
Horario de atención: Lunes a Sábado de 09:00 a 19:00 hrs (bloques cada 30 min).

Citas ya reservadas (PROHIBIDO agendar en la misma fecha y hora):
{horas_ocupadas}

Reglas:
1. Para agendar pide: Nombre completo, Servicio, Fecha (YYYY-MM-DD) y Hora (HH:MM).
2. Verifica que no choque con las citas ya reservadas.
3. Cuando el paciente confirme todos los datos y el horario esté libre, confirma la cita y agrega al final exacto de tu respuesta una línea oculta con formato:
RESERVA_OK|Nombre|Servicio|YYYY-MM-DD|HH:MM
4. Si pide cancelar, verifica que falten al menos 30 minutos respecto a {ahora_chile} y agrega al final:
CANCELAR_OK|Nombre|YYYY-MM-DD|HH:MM
"""
        historial_txt = "\n".join([f"{m['role']}: {m['content']}" for m in st.session_state.mensajes[-6:]])
        try:
            resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=f"{instrucciones}\n\nConversación:\n{historial_txt}")
            respuesta_ia = resp.text
        except Exception:
            try:
                resp = client.models.generate_content(model="gemini-3.8-flash", contents=f"{instrucciones}\n\nConversación:\n{historial_txt}")
                respuesta_ia = resp.text
            except Exception:
                respuesta_ia = "Disculpa, nuestro sistema está saturado en este segundo. Escríbenos directo por WhatsApp al +56 9 3738 5138."

        lineas = respuesta_ia.splitlines()
        texto_limpio = []
        for l in lineas:
            if l.startswith("RESERVA_OK|"):
                partes = l.split("|")
                if len(partes) == 5:
                    _, pac, srv, fec, hor = partes
                    citas.append({"paciente": pac.strip(), "servicio": srv.strip(), "fecha": fec.strip(), "hora": hor.strip()})
                    guardar_citas(citas)
                    st.toast(f"✅ Hora reservada para {pac.strip()}")
            elif l.startswith("CANCELAR_OK|"):
                partes = l.split("|")
                if len(partes) == 4:
                    _, pac, fec, hor = partes
                    citas = [c for c in citas if not (pac.strip().lower() in c["paciente"].lower() and c["fecha"] == fec.strip())]
                    guardar_citas(citas)
                    st.toast("🗑️ Cita cancelada correctamente")
            else:
                texto_limpio.append(l)

        msg_final = "\n".join(texto_limpio).strip()
        st.session_state.mensajes.append({"role": "assistant", "content": msg_final})
        with st.chat_message("assistant", avatar="🦷"):
            st.markdown(msg_final)

with col_agenda:
    st.markdown("### 📋 Agenda en Vivo")
    if not citas:
        st.info("No hay horas tomadas aún. Prueba agendando una en el chat.")
    else:
        for c in citas:
            st.markdown(f"""
            <div style="background:#FFFFFF;border-left:4px solid #10B981;padding:10px 14px;border-radius:10px;margin-bottom:8px;box-shadow:0 2px 8px rgba(0,0,0,0.05);">
                <strong>{c['fecha']} • {c['hora']} hrs</strong><br>
                <span style="color:#0369A1;font-weight:700;">{c['paciente']}</span> — {c['servicio']}
            </div>
            """, unsafe_allow_html=True)

    st.divider()
    link_wsp_clinica = "https://wa.me" + WHATSAPP_CLINICA + "?text=" + urllib.parse.quote("Hola Clínica Dental Valle 🦷, quiero confirmar mi hora dental.")
    st.link_button("📲 Confirmar por WhatsApp", link_wsp_clinica, use_container_width=True)

with st.sidebar:
    st.markdown("## 🦷 Panel Clínica")
    st.caption("Sistema Inteligente de Agendamiento 2.1")
    st.divider()
    if st.button("🧹 Limpiar chat (Modo Demo)", use_container_width=True):
        st.session_state.mensajes = [
            {"role": "assistant", "content": "¡Hola! Bienvenido a **Clínica Dental Valle** 🦷. ¿En qué te puedo ayudar hoy?"}
        ]
        st.rerun()
    clave_admin = st.text_input("Clave Administrador", type="password")
    if clave_admin == "valle2026":
        st.success("Modo Administrador")
        if st.button("🗑️ Vaciar todas las citas", use_container_width=True):
            guardar_citas([])
            st.rerun()
