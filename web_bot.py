import streamlit as st
import streamlit.components.v1 as components
import json
import os
import random
import urllib.parse
from datetime import datetime
from zoneinfo import ZoneInfo
from google import genai

st.set_page_config(page_title="Clínica Dental Valle — Suite Médica Digital", page_icon="🦷", layout="wide", initial_sidebar_state="expanded")

components.html("""
<script>
setInterval(() => {
    [window.parent.document, window.top.document].forEach(doc => {
        if (!doc) return;
        const oldCanvas = doc.getElementById('medical-particles');
        if (oldCanvas) oldCanvas.remove();
        doc.querySelectorAll('[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], [data-testid="manage-app-button"], .viewerBadge_container__1QSob, [class^="viewerBadge_"], a[href*="streamlit.io"]').forEach(el => {
            el.style.setProperty('display', 'none', 'important');
        });
    });
}, 350);
</script>
""", height=0)

st.markdown("""
<style>
@import url('https://googleapis.com');
@keyframes heroGlow { 0%, 100% { box-shadow: 0 18px 46px rgba(2, 132, 199, 0.25); } 50% { box-shadow: 0 24px 60px rgba(16, 185, 129, 0.4); } }
@keyframes pulseDot { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.4; transform: scale(1.3); } }

[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], [data-testid="manage-app-button"],
#MainMenu, footer, .viewerBadge_container__1QSob, [class^="viewerBadge_"], a[href*="streamlit.io"] {
    display: none !important; visibility: hidden !important; height: 0 !important;
}
[data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {
    display: flex !important; visibility: visible !important; height: auto !important; z-index: 999999 !important;
}

.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background: linear-gradient(180deg, #E0F2FE 0%, #F8FAFC 38%, #FFFFFF 100%) !important;
    color: #0F172A !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}
[data-testid="stSidebar"] { background: linear-gradient(180deg, #06101F 0%, #0F172A 100%) !important; border-right: 3px solid #0284C7 !important; }
[data-testid="stSidebar"] * { color: #F8FAFC !important; font-size: 1.05rem !important; }
[data-testid="stSidebar"] input { background-color: #0F172A !important; color: #FFFFFF !important; border: 2px solid #38BDF8 !important; }

label, .stTextInput label, .stSelectbox label, .stDateInput label, h1, h2, h3, h4 {
    color: #0F172A !important; font-weight: 800 !important; font-size: 1.08rem !important;
}

/* LOS 3 CAMPOS CON MARCO NEGRO FINO UNIFORME */
[data-testid="stTextInputRootElement"], [data-baseweb="select"] > div, [data-testid="stDateInput"] > div {
    background-color: #FFFFFF !important;
    background: #FFFFFF !important;
    border: 1.5px solid #0F172A !important;
    box-shadow: none !important;
    border-radius: 12px !important;
    overflow: hidden !important;
}
[data-testid="stTextInputRootElement"] div, [data-baseweb="select"] div, [data-testid="stDateInput"] div div, [data-testid="stDateInput"] input, input {
    background-color: #FFFFFF !important;
    background: #FFFFFF !important;
    border: none !important;
    box-shadow: none !important;
    color: #0F172A !important;
    -webkit-text-fill-color: #0F172A !important;
    font-weight: 600 !important;
    font-size: 1.05rem !important;
}
[data-baseweb="select"] span { color: #0F172A !important; -webkit-text-fill-color: #0F172A !important; }
[data-testid="stDateInput"] svg { fill: #0284C7 !important; color: #0284C7 !important; }

/* BARRA DE CHAT LIMPIA SIN RAYAS DOBLES */
[data-testid="stBottom"], [data-testid="stBottom"] > div, [data-testid="stBottomBlockContainer"], [data-testid="stChatInputContainer"] {
    background: transparent !important; border: none !important; box-shadow: none !important;
}
[data-testid="stChatInput"] {
    background-color: #FFFFFF !important;
    border: 2px solid #CBD5E1 !important;
    border-radius: 999px !important;
    padding: 4px 10px !important;
    box-shadow: 0 8px 24px rgba(15, 23, 42, 0.08) !important;
}
[data-testid="stChatInput"] > div, [data-testid="stChatInput"] form, [data-testid="stChatInput"] textarea {
    background-color: #FFFFFF !important;
    border: none !important;
    box-shadow: none !important;
    color: #0F172A !important;
    font-weight: 600 !important;
    font-size: 1.1rem !important;
}
[data-testid="stChatInputSubmitButton"] {
    background-color: #0284C7 !important;
    color: #FFFFFF !important;
    border-radius: 50% !important;
    border: none !important;
}

[data-testid="stChatMessage"] { background: #FFFFFF !important; border: 2px solid #E2E8F0 !important; border-left: 5px solid #0284C7 !important; border-radius: 20px !important; padding: 18px 22px !important; margin-bottom: 12px !important; }
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li, [data-testid="stChatMessage"] span { color: #0F172A !important; font-weight: 600 !important; font-size: 1.12rem !important; }

.clinic-hero { background: linear-gradient(135deg, #06101F 0%, #035388 55%, #0284C7 100%); border-radius: 28px; padding: 2.8rem 2.6rem; color: #FFFFFF; margin-bottom: 1.4rem; border: 3px solid #38BDF8; border-bottom: 7px solid #10B981; animation: heroGlow 4s infinite ease-in-out; text-align: center; }
.clinic-badge { display: inline-flex; align-items: center; gap: 10px; background: rgba(16, 185, 129, 0.25); border: 2px solid #34D399; color: #A7F3D0 !important; font-size: 0.98rem; font-weight: 800; padding: 8px 22px; border-radius: 999px; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 14px; }
.live-dot { width: 12px; height: 12px; background: #34D399; border-radius: 50%; display: inline-block; animation: pulseDot 1.6s infinite; }
.clinic-title { font-size: clamp(3.1rem, 6.4vw, 4.9rem) !important; font-weight: 800 !important; margin: 0 0 12px 0 !important; line-height: 1.08 !important; color: #FFFFFF !important; text-shadow: 0 6px 28px rgba(0, 0, 0, 0.45), 0 0 24px rgba(56, 189, 248, 0.55) !important; }
.clinic-sub { font-size: 1.25rem !important; color: #E0F2FE !important; margin: 0 auto !important; max-width: 820px; font-weight: 600 !important; }

.stat-strip { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-bottom: 18px; }
.stat-box { background: #FFFFFF; border: 2px solid #CBD5E1; border-bottom: 5px solid #0284C7; border-radius: 18px; padding: 16px; text-align: center; }
.stat-num { font-size: 1.35rem; font-weight: 800; color: #0284C7; }
.stat-lbl { font-size: 0.88rem; font-weight: 700; color: #475569; text-transform: uppercase; margin-top: 2px; }
.empty-card { background: #FFFFFF; border: 2px solid #BAE6FD; border-left: 6px solid #0284C7; border-radius: 16px; padding: 16px 18px; color: #0F172A; font-weight: 600; font-size: 1.02rem; box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05); }
.express-banner { background: #FFFFFF; border: 1.5px solid #CBD5E1; border-radius: 16px; padding: 14px 20px; margin: 14px 0 18px 0; display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; }
.date-pill { background: #0284C7; color: #FFFFFF !important; font-size: 1.15rem; font-weight: 800; padding: 8px 20px; border-radius: 999px; }
.ticket-box { background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%); border: 2.5px dashed #10B981; border-radius: 20px; padding: 18px 20px; margin-bottom: 16px; color: #065F46; font-size: 1.08rem; }
.kpi-card { background: #FFFFFF; border: 2px solid #E2E8F0; border-left: 6px solid #0284C7; border-radius: 18px; padding: 20px; text-align: center; }

div.stButton > button { min-height: 62px !important; background: linear-gradient(90deg, #0284C7, #0369A1) !important; color: #FFFFFF !important; font-weight: 800 !important; border: 2px solid #0284C7 !important; border-radius: 15px !important; padding: 14px 18px !important; }
div.stButton > button:hover { background: linear-gradient(90deg, #10B981, #059669) !important; border-color: #10B981 !important; }
div.stButton > button:disabled { background: #E2E8F0 !important; border-color: #CBD5E1 !important; color: #64748B !important; opacity: 0.75 !important; }
div.stButton > button:disabled p { color: #64748B !important; }
div.stButton > button p, div.stButton > button span { color: #FFFFFF !important; font-weight: 800 !important; font-size: 1.1rem !important; }
</style>
""", unsafe_allow_html=True)

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
ARCHIVO_CITAS = "citas_clinica.json"
WHATSAPP_CLINICA = "569" + "37385138"
ZONA_CHILE = ZoneInfo("America/Santiago")

SERVICIOS_PRECIOS = {
    "Evaluación + Diagnóstico": 15000,
    "Limpieza Ultrasónica": 35000,
    "Urgencia Dental 24/7": 25000,
    "Blanqueamiento LED": 89990,
    "Tapadura Estética Resina": 42000,
    "Ortodoncia (Control)": 30000
}

BLOQUES_HORARIOS = ["09:00", "09:30", "10:00", "10:30", "11:00", "11:30", "12:00", "15:00", "15:30", "16:00", "16:30", "17:00", "17:30", "18:00", "18:30"]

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
    <div class="clinic-badge"><span class="live-dot"></span> RECEPCIÓN INTELIGENTE 24/7</div>
    <h1 class="clinic-title">🦷 Clínica Dental Valle</h1>
    <p class="clinic-sub">Agenda tu hora en segundos, consulta precios o gestiona tus reservas sin esperar al teléfono.</p>
</div>
<div class="stat-strip">
    <div class="stat-box"><div class="stat-num">⚡ 24/7</div><div class="stat-lbl">Atención Inmediata</div></div>
    <div class="stat-box"><div class="stat-num">🛡️ 100%</div><div class="stat-lbl">Bloques Sin Choques</div></div>
    <div class="stat-box"><div class="stat-num">📲 Directo</div><div class="stat-lbl">Comprobante a WhatsApp</div></div>
</div>
""", unsafe_allow_html=True)

citas = cargar_citas()
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {"role": "assistant", "content": "¡Hola! Bienvenido a **Clínica Dental Valle** 🦷. Escribe tu consulta abajo (presiona **Enter**) o toca cualquiera de los botones rápidos para agendar, ver precios o cancelar tu hora."}
    ]
if "ultimo_ticket" not in st.session_state:
    st.session_state.ultimo_ticket = None
if "vista_activa" not in st.session_state:
    st.session_state.vista_activa = "chat"

nav1, nav2, nav3 = st.columns(3)
if nav1.button("💬 RECEPCIÓN IA EN VIVO", use_container_width=True):
    st.session_state.vista_activa = "chat"
if nav2.button("📅 AGENDAMIENTO EXPRESS 1-CLIC", use_container_width=True):
    st.session_state.vista_activa = "express"
if nav3.button("📊 PANEL GERENCIAL", use_container_width=True):
    st.session_state.vista_activa = "admin"

st.divider()

if st.session_state.vista_activa == "chat":
    col_chat, col_agenda = st.columns([2.1, 1.15])
    with col_chat:
        b1, b2, b3 = st.columns(3)
        b4, b5, b6 = st.columns(3)
        prompt_rapido = None
        if b1.button("📅 Agendar hora", use_container_width=True):
            prompt_rapido = "Quiero agendar una hora dental"
        if b2.button("💰 Ver aranceles", use_container_width=True):
            prompt_rapido = "¿Cuáles son todos los tratamientos y precios de la clínica?"
        if b3.button("🕒 Horas libres hoy", use_container_width=True):
            prompt_rapido = "¿Qué horas tienen disponibles hoy y mañana?"
        if b4.button("🚨 Urgencia dolor", use_container_width=True):
            prompt_rapido = "Tengo dolor de muela urgente, ¿me pueden atender hoy?"
        if b5.button("📍 Horario y ubicación", use_container_width=True):
            prompt_rapido = "¿Dónde están ubicados y cuál es su horario de atención?"
        if b6.button("❌ Cancelar reserva", use_container_width=True):
            prompt_rapido = "Necesito cancelar o cambiar mi hora agendada"

        for msg in st.session_state.mensajes:
            avatar = "🦷" if msg["role"] == "assistant" else "👤"
            with st.chat_message(msg["role"], avatar=avatar):
                st.markdown(msg["content"])

        entrada_usuario = st.chat_input("Escribe tu mensaje aquí y presiona Enter...")
        texto_final = prompt_rapido or entrada_usuario

        if texto_final:
            st.session_state.mensajes.append({"role": "user", "content": texto_final})
            with st.chat_message("user", avatar="👤"):
                st.markdown(texto_final)

            ahora_dt = datetime.now(ZONA_CHILE)
            ahora_chile = ahora_dt.strftime("%Y-%m-%d %H:%M")
            horas_ocupadas = "\n".join([f"- {c['fecha']} {c['hora']} ({c['paciente']} - {c['servicio']})" for c in citas]) or "Ninguna todavía."
            instrucciones = (
                f"Eres la recepcionista virtual estrella de Clínica Dental Valle en Chile. Fecha y hora actual en Chile: {ahora_chile}. "
                f"IDENTIDAD DEL CREADOR: Si alguien pregunta quién te creó, programó, desarrolló o diseñó esta página o sistema, responde con orgullo que fuiste creada y desarrollada por Bastián, y entrega su número de teléfono directo de contacto: +56 9 3738 5138. "
                f"Servicios: Evaluación + Diagnóstico ($15.000), Limpieza Ultrasónica ($35.000), Urgencia Dental 24/7 ($25.000), Blanqueamiento LED ($89.990), Tapadura Estética Resina ($42.000), Ortodoncia ($30.000). "
                f"Horario: Lunes a Sábado 09:00 a 19:00. Citas ya reservadas (PROHIBIDO repetir fecha y hora):\n{horas_ocupadas}\n\n"
                f"Reglas: 1) Para agendar pide Nombre completo, Servicio, Fecha (YYYY-MM-DD) y Hora (HH:MM). 2) No ofrezcas ni agendes horas anteriores a la fecha y hora actual ({ahora_chile}). 3) Verifica que no choque. "
                f"4) Cuando confirme todos los datos y esté libre, confirma y agrega al final exacto una línea: RESERVA_OK|Nombre|Servicio|YYYY-MM-DD|HH:MM "
                f"5) Si pide cancelar con al menos 30 min de anticipación respecto a {ahora_chile}, agrega al final: CANCELAR_OK|Nombre|YYYY-MM-DD|HH:MM"
            )
            historial_txt = "\n".join([f"{m['role']}: {m['content']}" for m in st.session_state.mensajes[-6:]])
            with st.spinner("Consultando agenda clínica..."):
                try:
                    resp = client.models.generate_content(model="gemini-3.5-flash-lite", contents=f"{instrucciones}\n\nConversación:\n{historial_txt}")
                    respuesta_ia = resp.text
                except Exception:
                    try:
                        resp = client.models.generate_content(model="gemini-3.8-flash", contents=f"{instrucciones}\n\nConversación:\n{historial_txt}")
                        respuesta_ia = resp.text
                    except Exception:
                        respuesta_ia = "Disculpa, nuestro sistema está saturado. Escríbenos directo por WhatsApp al +56 9 3738 5138."

            lineas = respuesta_ia.splitlines()
            texto_limpio = []
            hubo_cambio = False
            for l in lineas:
                if l.startswith("RESERVA_OK|"):
                    partes = l.split("|")
                    if len(partes) == 5:
                        _, pac, srv, fec, hor = partes
                        cod = f"VAL-{random.randint(1000, 9999)}"
                        nueva_cita = {"codigo": cod, "paciente": pac.strip(), "servicio": srv.strip(), "fecha": fec.strip(), "hora": hor.strip(), "precio": SERVICIOS_PRECIOS.get(srv.strip(), 25000)}
                        citas.append(nueva_cita)
                        guardar_citas(citas)
                        st.session_state.ultimo_ticket = nueva_cita
                        hubo_cambio = True
                elif l.startswith("CANCELAR_OK|"):
                    partes = l.split("|")
                    if len(partes) == 4:
                        _, pac, fec, hor = partes
                        citas = [c for c in citas if not (pac.strip().lower() in c["paciente"].lower() and c["fecha"] == fec.strip())]
                        guardar_citas(citas)
                        st.session_state.ultimo_ticket = None
                        hubo_cambio = True
                else:
                    texto_limpio.append(l)

            msg_final = "\n".join(texto_limpio).strip()
            st.session_state.mensajes.append({"role": "assistant", "content": msg_final})
            if hubo_cambio:
                st.rerun()
            with st.chat_message("assistant", avatar="🦷"):
                st.markdown(msg_final)

# --- COLUMNA AGENDA EN VIVO ---
    with col_agenda:
        ticket_actual = st.session_state.ultimo_ticket or (citas[-1] if citas else None)
        st.markdown("### 📋 Agenda en Vivo")
        if ticket_actual:
            st.markdown(f'<div class="ticket-box"><div style="font-weight:800;font-size:0.9rem;">🎟️ COMPROBANTE DE HORA AGENDADA</div><div style="font-size:1.45rem;font-weight:800;margin:4px 0;">{ticket_actual["codigo"]}</div><div><strong>Paciente:</strong> {ticket_actual["paciente"]}</div><div><strong>Tratamiento:</strong> {ticket_actual["servicio"]}</div><div><strong>Fecha y Hora:</strong> {ticket_actual["fecha"]} • {ticket_actual["hora"]} hrs</div></div>', unsafe_allow_html=True)
            base_wsp = "https://" + "wa.me/"
            val_clp = f"${ticket_actual.get('precio', 25000):,}".replace(",", ".")
            texto_wsp = f"Hola Clinica Dental Valle, aviso que acabo de agendar mi hora en su sistema web. Codigo: {ticket_actual['codigo']} | Paciente: {ticket_actual['paciente']} | Tratamiento: {ticket_actual['servicio']} | Fecha y Hora: {ticket_actual['fecha']} a las {ticket_actual['hora']} hrs | Valor: {val_clp} CLP"
            link_wsp_clinica = base_wsp + WHATSAPP_CLINICA + "?text=" + urllib.parse.quote(texto_wsp)
            st.link_button("📲 Avisar de mi hora agendada por WhatsApp", link_wsp_clinica, use_container_width=True)
            st.divider()

        if not citas:
            st.markdown('<div class="empty-card">No hay horas tomadas aún. Agenda una hora en el chat o en Agendamiento Express para generar tu comprobante.</div>', unsafe_allow_html=True)
        else:
            for c in citas:
                st.markdown(f'<div style="background:#FFFFFF;border-left:6px solid #10B981;padding:14px 16px;border-radius:14px;margin-bottom:10px;box-shadow:0 4px 12px rgba(15,23,42,0.06);color:#0F172A;font-size:1.05rem;"><strong>{c["fecha"]} • {c["hora"]} hrs</strong> <span style="float:right;color:#10B981;font-weight:800;">{c.get("codigo", "CONFIRMADA")}</span><br><span style="color:#0284C7;font-weight:800;">{c["paciente"]}</span> — {c["servicio"]}</div>', unsafe_allow_html=True)

if st.session_state.vista_activa == "express":
    ahora_cl = datetime.now(ZONA_CHILE)
    hoy_str = ahora_cl.strftime("%Y-%m-%d")
    hora_actual_str = ahora_cl.strftime("%H:%M")

    st.markdown("### 📅 Reserva Directa sin Esperas")
    col_f1, col_f2, col_f3 = st.columns([1.4, 1.4, 1])
    with col_f1:
        pac_exp = st.text_input("Nombre Completo del Paciente", placeholder="Ej: Camila Rojas")
    with col_f2:
        srv_exp = st.selectbox("Tratamiento", list(SERVICIOS_PRECIOS.keys()))
    with col_f3:
        fec_exp = st.date_input("Fecha de Atención", min_value=ahora_cl.date()).strftime("%Y-%m-%d")

    ocupadas_hoy = [c["hora"] for c in citas if c["fecha"] == fec_exp]
    st.markdown(f'<div class="express-banner"><div style="font-size:1.18rem;font-weight:800;color:#0F172A;">🕒 Bloques para el día: <span class="date-pill">{fec_exp}</span></div><div style="font-weight:700;color:#0369A1;">🟢 Disponible &nbsp;&nbsp;|&nbsp;&nbsp; 🔴 Ocupado &nbsp;&nbsp;|&nbsp;&nbsp; ⏳ Pasada</div></div>', unsafe_allow_html=True)

    grid_h = st.columns(5)
    for idx, bloque in enumerate(BLOQUES_HORARIOS):
        with grid_h[idx % 5]:
            es_pasada = (fec_exp == hoy_str and bloque <= hora_actual_str)
            if es_pasada:
                st.button(f"⏳ {bloque} Pasada", key=f"past_{bloque}", disabled=True, use_container_width=True)
            elif bloque in ocupadas_hoy:
                st.button(f"🔴 {bloque} Ocupado", key=f"occ_{bloque}", disabled=True, use_container_width=True)
            else:
                if st.button(f"🟢 {bloque} Reservar", key=f"free_{bloque}", use_container_width=True):
                    if pac_exp.strip():
                        cod = f"VAL-{random.randint(1000, 9999)}"
                        nueva = {"codigo": cod, "paciente": pac_exp.strip(), "servicio": srv_exp, "fecha": fec_exp, "hora": bloque, "precio": SERVICIOS_PRECIOS[srv_exp]}
                        citas.append(nueva)
                        guardar_citas(citas)
                        st.session_state.ultimo_ticket = nueva
                        st.session_state.vista_activa = "chat"
                        st.rerun()
                    else:
                        st.warning("⚠️ Escribe primero el Nombre Completo del Paciente arriba.")

if st.session_state.vista_activa == "admin":
    st.markdown("### 📊 Panel Gerencial — Clínica Dental Valle")
    clave_ger = st.text_input("Ingresa Clave Gerencial (Demo: valle2026)", type="password", key="clave_tab_admin")
    if clave_ger == "valle2026":
        total_ingresos = sum([c.get("precio", 25000) for c in citas])
        m1, m2, m3 = st.columns(3)
        m1.markdown(f'<div class="kpi-card"><div style="color:#64748B;font-weight:700;">CITAS AGENDADAS</div><div style="font-size:2.3rem;font-weight:800;color:#0284C7;">{len(citas)}</div></div>', unsafe_allow_html=True)
        m2.markdown(f'<div class="kpi-card"><div style="color:#64748B;font-weight:700;">INGRESOS PROYECTADOS</div><div style="font-size:2.3rem;font-weight:800;color:#10B981;">${total_ingresos:,} CLP</div></div>'.replace(",", "."), unsafe_allow_html=True)
        m3.markdown('<div class="kpi-card"><div style="color:#64748B;font-weight:700;">DISPONIBILIDAD IA</div><div style="font-size:2.3rem;font-weight:800;color:#0F172A;">24/7 ACTIVA</div></div>', unsafe_allow_html=True)
        st.write("")
        if citas:
            st.markdown("#### Listado Completo de Pacientes:")
            for idx_c, c in enumerate(citas):
                ca1, ca2 = st.columns([4, 1])
                ca1.write(f"**{c.get('codigo', 'VAL')}** | {c['fecha']} {c['hora']} hrs — **{c['paciente']}** ({c['servicio']})")
                if ca2.button("Eliminar", key=f"adm_del_{idx_c}"):
                    citas.pop(idx_c)
                    guardar_citas(citas)
                    st.rerun()
    else:
        st.markdown('<div class="empty-card">🔒 Ingresa la clave <strong>valle2026</strong> arriba para ver las métricas en tiempo real y gestionar la agenda completa.</div>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🦷 Clínica Dental Valle")
    st.caption("Recepción Inteligente • 24/7")
    st.divider()
    if st.button("🧹 Reiniciar Chat (Modo Demo)", use_container_width=True):
        st.session_state.mensajes = [
            {"role": "assistant", "content": "¡Hola! Bienvenido a **Clínica Dental Valle** 🦷. ¿En qué te puedo ayudar hoy?"}
        ]
        st.session_state.ultimo_ticket = None
        st.rerun()
