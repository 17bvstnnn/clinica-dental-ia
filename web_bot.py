import streamlit as st
import streamlit.components.v1 as components
import json
import os
import random
import urllib.parse
from datetime import datetime
from google import genai

st.set_page_config(page_title="Clínica Dental Valle — Suite Médica IA", page_icon="🦷", layout="wide", initial_sidebar_state="expanded")

components.html("""
<script>
const parentDoc = window.parent.document;
if (!parentDoc.getElementById('medical-particles')) {
    const canvas = parentDoc.createElement('canvas');
    canvas.id = 'medical-particles';
    canvas.style.position = 'fixed';
    canvas.style.top = '0';
    canvas.style.left = '0';
    canvas.style.width = '100vw';
    canvas.style.height = '100vh';
    canvas.style.pointerEvents = 'none';
    canvas.style.zIndex = '0';
    parentDoc.body.appendChild(canvas);
    const ctx = canvas.getContext('2d');
    let w = canvas.width = window.parent.innerWidth;
    let h = canvas.height = window.parent.innerHeight;
    window.parent.addEventListener('resize', () => { w = canvas.width = window.parent.innerWidth; h = canvas.height = window.parent.innerHeight; });
    const particles = Array.from({length: 65}, (_, idx) => ({ x: Math.random() * w, y: Math.random() * h, r: Math.random() * 2.6 + 0.8, vx: (Math.random() - 0.5) * 0.3, vy: -(Math.random() * 0.55 + 0.15), isTeal: idx % 2 === 0, alpha: Math.random() * 0.5 + 0.15 }));
    function draw() {
        ctx.clearRect(0, 0, w, h);
        for (let p of particles) {
            ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = p.isTeal ? `rgba(16, 185, 129, ${p.alpha})` : `rgba(2, 132, 199, ${p.alpha})`;
            ctx.shadowBlur = 8; ctx.shadowColor = p.isTeal ? '#10B981' : '#0284C7'; ctx.fill();
            p.x += p.vx; p.y += p.vy;
            if (p.y < -10) { p.y = h + 10; p.x = Math.random() * w; }
            if (p.x < -10) p.x = w + 10; if (p.x > w + 10) p.x = -10;
        }
        requestAnimationFrame(draw);
    }
    draw();
}
setInterval(() => {
    [window.parent.document, window.top.document].forEach(doc => {
        if (!doc) return;
        doc.querySelectorAll('[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], [data-testid="manage-app-button"], .viewerBadge_container__1QSob, [class^="viewerBadge_"], [class*="StatusWidget"], a[href*="streamlit.io"], button[title*="Manage app"]').forEach(el => {
            el.style.setProperty('display', 'none', 'important');
            el.style.setProperty('opacity', '0', 'important');
            el.style.setProperty('pointer-events', 'none', 'important');
        });
    });
}, 300);
</script>
""", height=0)

st.markdown("""
<style>
@import url('https://googleapis.com');
@keyframes heroGlow { 0%, 100% { box-shadow: 0 16px 40px rgba(2, 132, 199, 0.25); } 50% { box-shadow: 0 22px 55px rgba(16, 185, 129, 0.42); } }
@keyframes floatCard { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-5px); } }
@keyframes pulseDot { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.4; transform: scale(1.3); } }

[data-testid="stToolbar"], [data-testid="stDecoration"], [data-testid="stStatusWidget"], [data-testid="manage-app-button"],
#MainMenu, footer, .viewerBadge_container__1QSob, [class^="viewerBadge_"], a[href*="streamlit.io"] {
    display: none !important;
    visibility: hidden !important;
    height: 0 !important;
}

.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    background: radial-gradient(circle at 15% 0%, #E0F2FE 0%, #F8FAFC 45%, #FFFFFF 100%) !important;
    color: #0F172A !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}
[data-testid="stSidebar"] { background: linear-gradient(180deg, #0F172A 0%, #1E293B 100%) !important; border-right: 3px solid #0284C7 !important; }
[data-testid="stSidebar"] * { color: #F8FAFC !important; }
[data-testid="stSidebar"] input { background-color: #0F172A !important; color: #FFFFFF !important; border: 1.5px solid #38BDF8 !important; }

[data-testid="stBottom"], [data-testid="stBottom"] > div, [data-testid="stChatInputContainer"] {
    background: rgba(248, 250, 252, 0.96) !important;
    backdrop-filter: blur(12px) !important;
    border-top: 1px solid #CBD5E1 !important;
}
[data-testid="stChatInput"] { background-color: #FFFFFF !important; border: 2.5px solid #0284C7 !important; border-radius: 16px !important; box-shadow: 0 8px 25px rgba(2, 132, 199, 0.18) !important; }
[data-testid="stChatInput"] textarea { background-color: #FFFFFF !important; color: #0F172A !important; font-weight: 600 !important; font-size: 0.98rem !important; }
[data-testid="stChatInput"] textarea::placeholder { color: #64748B !important; }
[data-testid="stChatInputSubmitButton"] { background-color: #0284C7 !important; color: #FFFFFF !important; border-radius: 12px !important; }

[data-testid="stChatMessage"] { background: #FFFFFF !important; border: 1.5px solid #E2E8F0 !important; border-radius: 18px !important; padding: 14px 18px !important; margin-bottom: 10px !important; box-shadow: 0 6px 20px rgba(15, 23, 42, 0.05) !important; }
[data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li, [data-testid="stChatMessage"] span { color: #0F172A !important; font-weight: 500 !important; }

.clinic-hero { position: relative; z-index: 1; background: linear-gradient(135deg, #0F172A 0%, #0369A1 55%, #0284C7 100%); border-radius: 26px; padding: 2rem 2.2rem; color: #FFFFFF; margin-bottom: 1.2rem; border-bottom: 5px solid #10B981; animation: heroGlow 4s infinite ease-in-out; }
.clinic-badge { display: inline-flex; align-items: center; gap: 8px; background: rgba(16, 185, 129, 0.22); border: 1.5px solid #34D399; color: #A7F3D0; font-size: 0.78rem; font-weight: 800; padding: 5px 15px; border-radius: 999px; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 8px; }
.live-dot { width: 9px; height: 9px; background: #34D399; border-radius: 50%; display: inline-block; animation: pulseDot 1.6s infinite; }
.clinic-title { font-size: clamp(1.9rem, 4.2vw, 3rem); font-weight: 800; margin: 0 0 6px 0; letter-spacing: -0.02em; color: #FFFFFF !important; }
.clinic-sub { font-size: 1rem; color: #E0F2FE !important; margin: 0; font-weight: 500; }

.service-card { position: relative; z-index: 1; background: #FFFFFF; border: 1.5px solid #E2E8F0; border-top: 5px solid #0284C7; border-radius: 18px; padding: 18px; box-shadow: 0 10px 26px rgba(15, 23, 42, 0.06); transition: transform 0.2s ease, box-shadow 0.2s ease; animation: floatCard 4s ease-in-out infinite; margin-bottom: 14px; }
.service-card:hover { transform: translateY(-6px); border-top-color: #10B981; box-shadow: 0 16px 36px rgba(2, 132, 199, 0.18); }
.srv-name { font-weight: 800; font-size: 1.08rem; color: #0F172A; margin-bottom: 4px; }
.srv-price { font-weight: 800; font-size: 1.28rem; color: #0284C7; }
.srv-desc { font-size: 0.82rem; color: #64748B; margin-top: 6px; }
.ticket-box { background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%); border: 2px dashed #10B981; border-radius: 18px; padding: 16px 18px; margin-bottom: 14px; color: #065F46; box-shadow: 0 8px 20px rgba(16, 185, 129, 0.15); }
.kpi-card { background: #FFFFFF; border: 1.5px solid #E2E8F0; border-left: 5px solid #0284C7; border-radius: 16px; padding: 16px; text-align: center; box-shadow: 0 6px 18px rgba(0,0,0,0.05); }

div.stButton > button { background: linear-gradient(90deg, #0284C7, #0369A1) !important; color: #FFFFFF !important; font-weight: 800 !important; border: none !important; border-radius: 13px !important; padding: 12px 16px !important; box-shadow: 0 5px 16px rgba(2, 132, 199, 0.26) !important; transition: all 0.2s ease !important; }
div.stButton > button:hover { background: linear-gradient(90deg, #10B981, #059669) !important; transform: translateY(-2px) scale(1.02) !important; }
div.stButton > button p, div.stButton > button span { color: #FFFFFF !important; font-weight: 800 !important; }
</style>
""", unsafe_allow_html=True)

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
ARCHIVO_CITAS = "citas_clinica.json"
WHATSAPP_CLINICA = "569" + "37385138"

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
    <div class="clinic-badge"><span class="live-dot"></span> SUITE MÉDICA INTELIGENTE 24/7 • ILLAPEL & SALAMANCA</div>
    <h1 class="clinic-title">🦷 Clínica Dental Valle</h1>
    <p class="clinic-sub">Recepción automatizada con IA, agendamiento en 1 clic, calculadora de reembolsos Isapre/Fonasa y comprobantes digitales.</p>
</div>
""", unsafe_allow_html=True)

components.html("""
<style>*{box-sizing:border-box;margin:0;padding:0;font-family:sans-serif;}@keyframes marq{0%{transform:translateX(0);}100%{transform:translateX(-50%);}}.bar{background:#0F172A;border-radius:14px;padding:12px 0;overflow:hidden;white-space:nowrap;border-bottom:3px solid #10B981;}.trk{display:inline-block;animation:marq 20s linear infinite;color:#E0F2FE;font-size:13px;font-weight:800;letter-spacing:2px;}</style>
<div class="bar"><div class="trk">✓ ATENCIÓN DE URGENCIAS DENTALES • ✓ REEMBOLSO ISAPRE Y BONO FONASA • ✓ EQUIPAMIENTO DIGITAL • ✓ ESPECIALISTAS CERTIFICADOS • ✓ ATENCIÓN DE URGENCIAS DENTALES • ✓ REEMBOLSO ISAPRE Y BONO FONASA • ✓ EQUIPAMIENTO DIGITAL • ✓ ESPECIALISTAS CERTIFICADOS • </div></div>
""", height=48)

citas = cargar_citas()
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [{"role": "assistant", "content": "¡Hola! Bienvenido a **Clínica Dental Valle** 🦷. Escribe tu consulta abajo (presiona **Enter**) o toca cualquiera de los botones rápidos para agendar, cotizar reembolsos o cancelar tu hora."}]
if "ultimo_ticket" not in st.session_state:
    st.session_state.ultimo_ticket = None

tab_chat, tab_express, tab_equipo, tab_admin = st.tabs([
    "💬 RECEPCIÓN IA EN VIVO",
    "📅 AGENDAMIENTO EXPRESS 1-CLIC",
    "👨‍⚕️ ESPECIALISTAS Y REEMBOLSOS",
    "📊 PANEL GERENCIAL Y MÉTRICAS"
])

with tab_chat:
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
        if b5.button("🏥 Convenios Isapre/Fonasa", use_container_width=True):
            prompt_rapido = "¿Tienen convenio con Fonasa y boleta reembolsable para Isapres?"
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

            ahora_chile = datetime.now().strftime("%Y-%m-%d %H:%M")
            horas_ocupadas = "\n".join([f"- {c['fecha']} {c['hora']} ({c['paciente']} - {c['servicio']})" for c in citas]) or "Ninguna todavía."
            instrucciones = f"Eres la recepcionista virtual estrella de Clínica Dental Valle en Illapel, Chile. Fecha y hora actual: {ahora_chile}. Servicios: Evaluación + Diagnóstico ($15.000), Limpieza Ultrasónica ($35.000), Urgencia Dental 24/7 ($25.000), Blanqueamiento LED ($89.990), Tapadura Estética Resina ($42.000), Ortodoncia ($30.000). Convenios: Boleta reembolsable Isapres y arancel preferencial Fonasa. Horario: Lunes a Sábado 09:00 a 19:00. Citas ya reservadas (PROHIBIDO repetir fecha y hora):\n{horas_ocupadas}\n\nReglas: 1) Para agendar pide Nombre completo, Servicio, Fecha (YYYY-MM-DD) y Hora (HH:MM). 2) Verifica que no choque. 3) Cuando confirme todos los datos y esté libre, confirma y agrega al final exacto una línea: RESERVA_OK|Nombre|Servicio|YYYY-MM-DD|HH:MM 4) Si pide cancelar con al menos 30 min de anticipación respecto a {ahora_chile}, agrega al final: CANCELAR_OK|Nombre|YYYY-MM-DD|HH:MM"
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
                        st.toast(f"✅ Hora confirmada • Código {cod}")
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
        if st.session_state.ultimo_ticket:
            tk = st.session_state.ultimo_ticket
            st.markdown(f'<div class="ticket-box"><div style="font-weight:800;font-size:0.85rem;">🎟️ COMPROBANTE DIGITAL</div><div style="font-size:1.3rem;font-weight:800;margin:4px 0;">{tk["codigo"]}</div><div><strong>Paciente:</strong> {tk["paciente"]}</div><div><strong>Tratamiento:</strong> {tk["servicio"]}</div><div><strong>Fecha y Hora:</strong> {tk["fecha"]} • {tk["hora"]} hrs</div></div>', unsafe_allow_html=True)

        st.markdown("### 📋 Agenda en Vivo")
        if not citas:
            st.info("No hay horas tomadas aún. Agenda en el chat o en la pestaña Express.")
        else:
            for c in citas:
                st.markdown(f'<div style="background:#FFFFFF;border-left:5px solid #10B981;padding:12px 14px;border-radius:12px;margin-bottom:10px;box-shadow:0 4px 12px rgba(15,23,42,0.06);color:#0F172A;"><strong>{c["fecha"]} • {c["hora"]} hrs</strong> <span style="float:right;color:#10B981;font-weight:800;">{c.get("codigo", "CONFIRMADA")}</span><br><span style="color:#0284C7;font-weight:800;">{c["paciente"]}</span> — {c["servicio"]}</div>', unsafe_allow_html=True)

        st.divider()
        link_wsp_clinica = "https://wa.me" + WHATSAPP_CLINICA + "?text=" + urllib.parse.quote("Hola Clínica Dental Valle 🦷, quiero confirmar mi hora dental.")
        st.link_button("📲 Enviar comprobante por WhatsApp", link_wsp_clinica, use_container_width=True)

with tab_express:
    st.markdown("### 📅 Reserva Directa sin Esperas (Selecciona Fecha y Bloque Libre)")
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1:
        pac_exp = st.text_input("Nombre Completo del Paciente", placeholder="Ej: Camila Rojas")
    with col_f2:
        srv_exp = st.selectbox("Tratamiento", list(SERVICIOS_PRECIOS.keys()))
    with col_f3:
        fec_exp = st.date_input("Fecha de Atención", min_value=datetime.today()).strftime("%Y-%m-%d")

    ocupadas_hoy = [c["hora"] for c in citas if c["fecha"] == fec_exp]
    st.markdown(f"#### Horarios para el `{fec_exp}` (🟢 Disponible • 🔴 Ocupado):")
    grid_h = st.columns(5)
    for idx, bloque in enumerate(BLOQUES_HORARIOS):
        with grid_h[idx % 5]:
            if bloque in ocupadas_hoy:
                st.button(f"🔴 {bloque} Ocupado", key=f"occ_{bloque}", disabled=True, use_container_width=True)
            else:
                if st.button(f"🟢 {bloque} Reservar", key=f"free_{bloque}", use_container_width=True):
                    if pac_exp.strip():
                        cod = f"VAL-{random.randint(1000, 9999)}"
                        nueva = {"codigo": cod, "paciente": pac_exp.strip(), "servicio": srv_exp, "fecha": fec_exp, "hora": bloque, "precio": SERVICIOS_PRECIOS[srv_exp]}
                        citas.append(nueva)
                        guardar_citas(citas)
                        st.session_state.ultimo_ticket = nueva
                        st.success(f"✅ ¡Hora reservada! Código {cod} • {pac_exp} el {fec_exp} a las {bloque} hrs.")
                        st.rerun()
                    else:
                        st.warning("⚠️ Escribe primero el Nombre Completo del Paciente arriba.")

with tab_equipo:
    st.markdown("### 🧮 Calculadora de Reembolso Isapre / Fonasa")
    cc1, cc2 = st.columns(2)
    with cc1:
        trat_calc = st.selectbox("Selecciona tu tratamiento a cotizar", list(SERVICIOS_PRECIOS.keys()), key="calc_srv")
    with cc2:
        prev_calc = st.selectbox("Tu Previsión de Salud", ["Isapre (Reembolso 60%)", "Isapre (Reembolso 80%)", "Fonasa (Bono Preferencial 40%)", "Particular (Sin Previsión)"])
    valor_total = SERVICIOS_PRECIOS[trat_calc]
    porc = 0.60 if "60%" in prev_calc else (0.80 if "80%" in prev_calc else (0.40 if "40%" in prev_calc else 0.0))
    copago = int(valor_total * (1 - porc))
    st.info(f"💰 **Arancel Normal:** `${valor_total:,} CLP`  |  **Bonificación Estimada:** `-${int(valor_total * porc):,} CLP`  |  **Tu Copago Final:** **`${copago:,} CLP`**".replace(",", "."))

    st.divider()
    st.markdown("### 👨‍⚕️ Equipo Médico Especialista")
    d1, d2, d3 = st.columns(3)
    with d1:
        st.markdown('<div class="service-card"><div class="srv-name">Dr. Sebastián Morales</div><div class="srv-price">Implantología y Urgencias</div><div class="srv-desc">Universidad de Chile • 12 años de experiencia clínica.</div></div>', unsafe_allow_html=True)
    with d2:
        st.markdown('<div class="service-card"><div class="srv-name">Dra. Valentina Araya</div><div class="srv-price">Estética Dental y Blanqueamiento</div><div class="srv-desc">Especialista en rehabilitación oral y diseño de sonrisa.</div></div>', unsafe_allow_html=True)
    with d3:
        st.markdown('<div class="service-card"><div class="srv-name">Dr. Matías Contreras</div><div class="srv-price">Ortodoncia Invisible y Brackets</div><div class="srv-desc">Certificación internacional en alineadores dentales.</div></div>', unsafe_allow_html=True)

with tab_admin:
    st.markdown("### 📊 Panel Gerencial — Clínica Dental Valle")
    clave_ger = st.text_input("Ingresa Clave Gerencial (Demo: valle2026)", type="password", key="clave_tab_admin")
    if clave_ger == "valle2026":
        total_ingresos = sum([c.get("precio", 25000) for c in citas])
        m1, m2, m3 = st.columns(3)
        m1.markdown(f'<div class="kpi-card"><div style="color:#64748B;font-weight:700;">CITAS AGENDADAS</div><div style="font-size:2rem;font-weight:800;color:#0284C7;">{len(citas)}</div></div>', unsafe_allow_html=True)
        m2.markdown(f'<div class="kpi-card"><div style="color:#64748B;font-weight:700;">INGRESOS PROYECTADOS</div><div style="font-size:2rem;font-weight:800;color:#10B981;">${total_ingresos:,} CLP</div></div>'.replace(",", "."), unsafe_allow_html=True)
        m3.markdown('<div class="kpi-card"><div style="color:#64748B;font-weight:700;">DISPONIBILIDAD IA</div><div style="font-size:2rem;font-weight:800;color:#0F172A;">24/7 ACTIVA</div></div>', unsafe_allow_html=True)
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
        st.info("🔒 Ingresa la clave `valle2026` para ver las métricas en tiempo real y gestionar la agenda completa.")

with st.sidebar:
    st.markdown("## 🦷 Clínica Dental Valle")
    st.caption("Suite Médica Corporativa • v4.0")
    st.divider()
    if st.button("🧹 Reiniciar Chat (Modo Demo)", use_container_width=True):
        st.session_state.mensajes = [
            {"role": "assistant", "content": "¡Hola! Bienvenido a **Clínica Dental Valle** 🦷. ¿En qué te puedo ayudar hoy?"}
        ]
        st.session_state.ultimo_ticket = None
        st.rerun()
