import streamlit as st
from groq import Groq
import os
from dotenv import load_dotenv
import tempfile
import base64
import json
import plotly.graph_objects as go

load_dotenv()

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.set_page_config(page_title="CrimeScope AI", page_icon="🔍", layout="wide")

st.title("🔍 CrimeScope AI")
st.subheader("AI-Powered Crime Scene Reconstruction & Simulation System")
st.markdown("Upload audio and visual evidence to reconstruct and simulate the most accurate crime scene possible.")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📸 Visual Evidence")
    image_file = st.file_uploader("Upload crime scene image", type=["jpg", "jpeg", "png"])
    if image_file:
        st.image(image_file, caption="Uploaded Evidence", use_container_width=True)

with col2:
    st.markdown("### 🎙️ Audio Evidence")
    audio_file = st.file_uploader("Upload audio evidence", type=["mp3", "wav", "m4a", "ogg"])
    if audio_file:
        st.audio(audio_file)

st.markdown("---")


def generate_simulation(image_analysis, audio_transcript):
    if image_analysis:
        visual_part = image_analysis
    else:
        visual_part = "No visual evidence."

    if audio_transcript:
        audio_part = audio_transcript
    else:
        audio_part = "No audio evidence."

    prompt = f"""You are a forensic simulation expert. Based on the following evidence analysis, generate a JSON object that represents the crime scene layout for simulation.

VISUAL EVIDENCE ANALYSIS:
{visual_part}

AUDIO EVIDENCE TRANSCRIPT:
{audio_part}

Return ONLY a valid JSON object with NO extra text, NO markdown, NO backticks. Just raw JSON like this:
{{
  "room_width": 10,
  "room_height": 10,
  "room_label": "Crime Scene Location Name",
  "objects": [
    {{"id": "V1", "label": "Victim", "x": 3, "y": 4, "type": "victim", "description": "Found face down"}},
    {{"id": "S1", "label": "Suspect Entry", "x": 1, "y": 1, "type": "suspect", "description": "Entry point"}},
    {{"id": "E1", "label": "Evidence #1", "x": 5, "y": 6, "type": "evidence", "description": "Blood spatter"}},
    {{"id": "E2", "label": "Weapon", "x": 7, "y": 3, "type": "weapon", "description": "Found near wall"}}
  ],
  "movements": [
    {{"from_x": 1, "from_y": 1, "to_x": 3, "to_y": 4, "label": "Suspect movement", "color": "red"}},
    {{"from_x": 3, "from_y": 4, "to_x": 7, "to_y": 3, "label": "Weapon trajectory", "color": "orange"}}
  ],
  "timeline": [
    {{"step": 1, "time": "T+0 min", "event": "Suspect enters the scene"}},
    {{"step": 2, "time": "T+2 min", "event": "Confrontation begins"}},
    {{"step": 3, "time": "T+5 min", "event": "Victim incapacitated"}},
    {{"step": 4, "time": "T+8 min", "event": "Suspect flees, weapon discarded"}}
  ]
}}

Make it accurate to the evidence provided. Use realistic positions and descriptions."""

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content


def render_simulation(sim_data):
    fig = go.Figure()

    fig.add_shape(type="rect",
        x0=0, y0=0,
        x1=sim_data["room_width"],
        y1=sim_data["room_height"],
        line=dict(color="white", width=3),
        fillcolor="rgba(20,20,40,0.8)"
    )

    for obj in sim_data.get("objects", []):
        obj_type = obj["type"]

        if obj_type == "victim":
            color = "#FF4B4B"
            symbol = "circle"
            size = 20
            emoji = "🔴"
        elif obj_type == "suspect":
            color = "#FFA500"
            symbol = "triangle-up"
            size = 18
            emoji = "🟠"
        elif obj_type == "evidence":
            color = "#FFD700"
            symbol = "diamond"
            size = 16
            emoji = "🟡"
        elif obj_type == "weapon":
            color = "#FF69B4"
            symbol = "cross"
            size = 18
            emoji = "⚔️"
        else:
            color = "#00BFFF"
            symbol = "square"
            size = 14
            emoji = "🔵"

        fig.add_trace(go.Scatter(
            x=[obj["x"]],
            y=[obj["y"]],
            mode="markers+text",
            marker=dict(
                symbol=symbol,
                size=size,
                color=color,
                line=dict(color="white", width=2)
            ),
            text=emoji + " " + obj["label"],
            textposition="top center",
            textfont=dict(color="white", size=10),
            hovertemplate="<b>" + obj["label"] + "</b><br>" + obj["description"] + "<extra></extra>",
            name=obj["label"],
            showlegend=True
        ))

    for move in sim_data.get("movements", []):
        arrow_color = move.get("color", "white")

        fig.add_annotation(
            x=move["to_x"], y=move["to_y"],
            ax=move["from_x"], ay=move["from_y"],
            axref="x", ayref="y",
            xref="x", yref="y",
            arrowhead=3,
            arrowsize=1.5,
            arrowwidth=2,
            arrowcolor=arrow_color,
            opacity=0.7
        )

        mid_x = (move["from_x"] + move["to_x"]) / 2
        mid_y = (move["from_y"] + move["to_y"]) / 2

        fig.add_annotation(
            x=mid_x, y=mid_y,
            text="<b>" + move["label"] + "</b>",
            showarrow=False,
            font=dict(color=arrow_color, size=9),
            bgcolor="rgba(0,0,0,0.5)"
        )

    room_label = sim_data.get("room_label", "Unknown Location")

    fig.update_layout(
        title=dict(
            text="🗺️ Crime Scene Simulation — " + room_label,
            font=dict(color="white", size=18)
        ),
        paper_bgcolor="#0E1117",
        plot_bgcolor="rgba(20,20,40,0.8)",
        xaxis=dict(
            range=[-0.5, sim_data["room_width"] + 0.5],
            showgrid=True, gridcolor="rgba(255,255,255,0.1)",
            zeroline=False, tickfont=dict(color="white"),
            title=dict(text="← Width →", font=dict(color="gray"))
        ),
        yaxis=dict(
            range=[-0.5, sim_data["room_height"] + 0.5],
            showgrid=True, gridcolor="rgba(255,255,255,0.1)",
            zeroline=False, tickfont=dict(color="white"),
            title=dict(text="← Depth →", font=dict(color="gray"))
        ),
        legend=dict(
            font=dict(color="white"),
            bgcolor="rgba(0,0,0,0.5)",
            bordercolor="white",
            borderwidth=1
        ),
        height=550,
        margin=dict(l=40, r=40, t=60, b=40)
    )

    return fig


if st.button("🔬 Analyze & Simulate Crime Scene", type="primary", use_container_width=True):

    if not image_file and not audio_file:
        st.error("Please upload at least one piece of evidence.")
    else:
        with st.spinner("Analyzing evidence... Please wait."):

            audio_transcript = ""
            image_analysis = ""

            if audio_file:
                st.info("🎙️ Transcribing audio evidence...")

                file_ext = audio_file.name.split(".")[-1]
                tmp = tempfile.NamedTemporaryFile(delete=False, suffix="." + file_ext)
                tmp.write(audio_file.read())
                tmp.close()
                tmp_path = tmp.name

                try:
                    audio_bytes = open(tmp_path, "rb").read()
                    transcription = groq_client.audio.transcriptions.create(
                        file=(audio_file.name, audio_bytes),
                        model="whisper-large-v3",
                    )
                    audio_transcript = transcription.text
                except Exception as e:
                    audio_transcript = "Audio processing error: " + str(e)

                os.unlink(tmp_path)

            if image_file:
                st.info("📸 Analyzing visual evidence...")

                try:
                    img_bytes = image_file.read()
                    image_data = base64.b64encode(img_bytes).decode("utf-8")

                    ext = image_file.name.split(".")[-1].lower()
                    if ext == "jpg" or ext == "jpeg":
                        mime = "image/jpeg"
                    else:
                        mime = "image/png"

                    img_url = "data:" + mime + ";base64," + image_data

                    vision_response = groq_client.chat.completions.create(
                        model="meta-llama/llama-4-scout-17b-16e-instruct",
                        messages=[{
                            "role": "user",
                            "content": [
                                {"type": "image_url", "image_url": {"url": img_url}},
                                {"type": "text", "text": "You are a forensic analyst. Analyze this crime scene image in detail. Describe: 1) Physical evidence visible, 2) Spatial layout and exact positions of objects and people, 3) Signs of struggle or activity, 4) Potential timeline indicators, 5) Room dimensions estimation. Be thorough and professional."}
                            ]
                        }]
                    )
                    image_analysis = vision_response.choices[0].message.content
                except Exception as e:
                    image_analysis = "Image analysis error: " + str(e)

            st.info("📋 Generating reconstruction report...")
            report = ""

            if image_analysis:
                visual_section = image_analysis
            else:
                visual_section = "No visual evidence provided."

            if audio_transcript:
                audio_section = audio_transcript
            else:
                audio_section = "No audio evidence provided."

            try:
                report_prompt = f"""You are a senior forensic investigator. Generate a comprehensive crime scene reconstruction report.

VISUAL EVIDENCE ANALYSIS:
{visual_section}

AUDIO EVIDENCE TRANSCRIPT:
{audio_section}

Generate a structured report with:
1. EXECUTIVE SUMMARY
2. EVIDENCE INVENTORY
3. CRIME SCENE RECONSTRUCTION (step by step)
4. TIMELINE ESTIMATION
5. KEY FINDINGS & ANOMALIES
6. INVESTIGATIVE RECOMMENDATIONS
7. CONFIDENCE SCORE (out of 100)

Be professional, detailed, and analytical."""

                report_response = groq_client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": report_prompt}]
                )
                report = report_response.choices[0].message.content
            except Exception as e:
                st.error("Report error: " + str(e))

            st.info("🗺️ Generating crime scene simulation...")
            sim_data = None

            try:
                sim_raw = generate_simulation(image_analysis, audio_transcript)
                sim_raw = sim_raw.strip()

                if sim_raw.startswith("```"):
                    parts = sim_raw.split("```")
                    sim_raw = parts[1]
                    if sim_raw.startswith("json"):
                        sim_raw = sim_raw[4:]

                sim_data = json.loads(sim_raw)
            except Exception as e:
                st.warning("Simulation rendering issue: " + str(e))

        st.success("✅ Analysis & Simulation Complete!")
        st.markdown("---")

        if sim_data:
            st.markdown("## 🗺️ Crime Scene Simulation")
            fig = render_simulation(sim_data)
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("### ⏱️ Reconstructed Event Timeline")
            timeline = sim_data.get("timeline", [])

            for event in timeline:
                html_block = f"""<div style='background:rgba(255,75,75,0.1);border-left:4px solid #FF4B4B;
                padding:10px;margin:8px 0;border-radius:4px'>
                <b style='color:#FF4B4B'>Step {event['step']} — {event['time']}</b><br>
                <span style='color:white'>{event['event']}</span></div>"""
                st.markdown(html_block, unsafe_allow_html=True)

        st.markdown("---")

        st.markdown("## 📋 Crime Scene Reconstruction Report")

        if audio_transcript:
            with st.expander("🎙️ Audio Transcript"):
                st.write(audio_transcript)

        if image_analysis:
            with st.expander("📸 Visual Evidence Analysis"):
                st.write(image_analysis)

        if report:
            st.markdown(report)

            if sim_data:
                sim_json = json.dumps(sim_data, indent=2)
            else:
                sim_json = "N/A"

            full_output = "CRIME SCENE SIMULATION DATA:\n" + sim_json + "\n\n---\n\nCRIME SCENE REPORT:\n" + report

            st.download_button(
                label="📥 Download Full Report",
                data=full_output,
                file_name="crimescope_full_report.txt",
                mime="text/plain"
            )

st.markdown("---")
st.caption("CrimeScope AI — Built with Groq LLaMA Vision & Whisper AI | For investigative use only")