"""
PROYECTO 2: Pipeline de Automatización de Contenido
=====================================================
Toma un texto largo y genera automáticamente 3 piezas de contenido:
  1. Resumen para Slack
  2. Post para LinkedIn
  3. Análisis de sentimiento
Salida en JSON estructurado, listo para conectar con Make.com / n8n.

Uso:
    python pipeline.py --input articulo.txt --key TU_API_KEY
    python pipeline.py --text "Pega aquí tu texto largo..." --key TU_API_KEY
    python pipeline.py --input articulo.txt --key TU_API_KEY --save
"""

import os
import json
import argparse
from datetime import datetime
from pathlib import Path
from google import genai

# ── CONFIG ─────────────────────────────────────────────────────────────────────
MODEL      = "gemini-2.5-flash"
OUTPUT_DIR = "./outputs"

SYSTEM_PROMPT = """Eres un experto en marketing de contenidos y comunicación corporativa.
Tu especialidad es transformar textos largos en piezas de contenido de alto impacto
para distintas plataformas digitales.

Reglas obligatorias:
- Responde ÚNICAMENTE con el JSON solicitado, sin ningún texto adicional.
- No uses markdown, comillas triples ni etiquetas.
- El JSON debe ser válido y parseable directamente."""

USER_PROMPT_TEMPLATE = """Analiza el siguiente texto y genera exactamente este JSON:

{{
  "metadata": {{
    "processed_at": "<timestamp ISO 8601>",
    "word_count": <número entero>,
    "language": "<código ISO 639-1, ej: es>"
  }},
  "slack_summary": {{
    "title": "<título corto, máx 60 caracteres>",
    "body": "<resumen de 3-5 puntos clave en formato bullet usando •, máx 300 caracteres>",
    "emoji": "<emoji relevante>",
    "urgency": "<low|medium|high>"
  }},
  "linkedin_post": {{
    "hook": "<primera línea impactante que detiene el scroll, máx 150 caracteres>",
    "body": "<desarrollo del post, 3-4 párrafos, tono profesional pero humano>",
    "cta": "<llamada a la acción>",
    "hashtags": ["<hashtag1>", "<hashtag2>", "<hashtag3>", "<hashtag4>", "<hashtag5>"],
    "estimated_reach": "<low|medium|high>"
  }},
  "sentiment_analysis": {{
    "overall_score": <número de -1.0 a 1.0>,
    "label": "<muy_negativo|negativo|neutral|positivo|muy_positivo>",
    "confidence": <número de 0.0 a 1.0>,
    "emotions": {{
      "joy": <0.0-1.0>,
      "trust": <0.0-1.0>,
      "anticipation": <0.0-1.0>,
      "fear": <0.0-1.0>,
      "surprise": <0.0-1.0>
    }},
    "key_topics": ["<tema1>", "<tema2>", "<tema3>"],
    "tone": "<formal|informal|técnico|inspiracional|urgente|neutral>",
    "recommendations": "<1-2 recomendaciones concretas para mejorar el impacto del mensaje>"
  }}
}}

TEXTO A ANALIZAR:
\"\"\"
{text}
\"\"\"

Responde SOLO con el JSON, sin texto adicional."""


# ── Core ───────────────────────────────────────────────────────────────────────

def run_pipeline(text: str, api_key: str | None = None) -> dict:
    """Ejecuta el pipeline completo y devuelve un dict con las 3 piezas de contenido."""
    key = api_key or os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=key)

    print("🔄 Enviando texto al modelo… ", end="", flush=True)

    response = client.models.generate_content(
        model=MODEL,
        contents=USER_PROMPT_TEMPLATE.format(text=text.strip()),
        config={"system_instruction": SYSTEM_PROMPT},
    )

    raw = response.text.strip()
    print("✅ Respuesta recibida.")

    # Limpiar posibles restos de markdown
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()

    try:
        result = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"⚠️  Error al parsear JSON: {e}")
        print("Raw response:", raw[:500])
        raise

    # Inyectar timestamp real si el modelo lo dejó vacío
    result.setdefault("metadata", {})
    if not result["metadata"].get("processed_at"):
        result["metadata"]["processed_at"] = datetime.utcnow().isoformat() + "Z"

    return result


def save_output(result: dict, source_name: str = "output") -> Path:
    """Guarda el JSON en disco con timestamp en el nombre."""
    Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)
    ts   = datetime.now().strftime("%Y%m%d_%H%M%S")
    name = f"{source_name}_{ts}.json"
    path = Path(OUTPUT_DIR) / name
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    return path


def pretty_print(result: dict) -> None:
    """Imprime un resumen legible en la terminal."""
    print("\n" + "═" * 60)
    print("📊  RESULTADOS DEL PIPELINE")
    print("═" * 60)

    meta = result.get("metadata", {})
    print(f"\n🕐 Procesado en: {meta.get('processed_at', 'N/A')}")
    print(f"📝 Palabras:     {meta.get('word_count', 'N/A')}")
    print(f"🌍 Idioma:       {meta.get('language', 'N/A')}")

    slack = result.get("slack_summary", {})
    print(f"\n{'─'*40}")
    print(f"💬 SLACK  {slack.get('emoji', '')}  [{slack.get('urgency','').upper()}]")
    print(f"   {slack.get('title', '')}")
    print(f"   {slack.get('body', '')}")

    li = result.get("linkedin_post", {})
    print(f"\n{'─'*40}")
    print(f"💼 LINKEDIN  [{li.get('estimated_reach','').upper()} REACH]")
    print(f"   Hook: {li.get('hook', '')}")
    print(f"   Tags: {' '.join(li.get('hashtags', []))}")

    sa    = result.get("sentiment_analysis", {})
    score = sa.get("overall_score", 0)
    label = sa.get("label", "")
    conf  = sa.get("confidence", 0)
    filled = int((score + 1) * 5)
    bar   = "█" * filled + "░" * (10 - filled)
    print(f"\n{'─'*40}")
    print(f"🎭 SENTIMIENTO:  {label.upper()}  [{bar}]  score={score:+.2f}  conf={conf:.0%}")
    print(f"   Tono:  {sa.get('tone', '')}")
    print(f"   Temas: {', '.join(sa.get('key_topics', []))}")
    print(f"   💡 {sa.get('recommendations', '')}")
    print("═" * 60 + "\n")


# ── CLI ────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Pipeline de automatización de contenido con IA")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input",  "-i", help="Ruta al archivo de texto")
    group.add_argument("--text",   "-t", help="Texto directo como string")
    parser.add_argument("--key",   "-k", help="Gemini API key (o usa GEMINI_API_KEY)")
    parser.add_argument("--save",  "-s", action="store_true", help="Guardar JSON en disco")
    args = parser.parse_args()

    if args.input:
        path = Path(args.input)
        if not path.exists():
            print(f"❌ Archivo no encontrado: {path}")
            exit(1)
        text        = path.read_text(encoding="utf-8")
        source_name = path.stem
    else:
        text        = args.text
        source_name = "cli_input"

    result = run_pipeline(text, api_key=args.key)
    pretty_print(result)

    if args.save:
        saved = save_output(result, source_name)
        print(f"💾 JSON guardado en: {saved}\n")
    else:
        print("💡 Agrega --save para guardar el JSON en disco.\n")
