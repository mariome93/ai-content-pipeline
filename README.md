# 🔄 AI Content Pipeline — Automatización de Contenido

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-2.0_Flash-4285F4?style=flat&logo=google&logoColor=white)
![JSON](https://img.shields.io/badge/Output-Structured_JSON-6366F1?style=flat)
![Make.com](https://img.shields.io/badge/Integrable-Make.com_/_n8n-22C55E?style=flat)
![License](https://img.shields.io/badge/License-MIT-22C55E?style=flat)

> Script que toma cualquier texto largo y genera automáticamente **3 piezas de contenido listas para publicar**, devueltas en JSON estructurado para integrar con Make.com, n8n o cualquier sistema externo.

---

## ✨ ¿Qué genera?

**1 input → 3 outputs en JSON:**

| Output | Descripción |
|---|---|
| `slack_summary` | Resumen con bullets, emoji y nivel de urgencia |
| `linkedin_post` | Hook + cuerpo + hashtags + estimación de alcance |
| `sentiment_analysis` | Score, emociones, tono, temas clave y recomendaciones |

---

## 🚀 Instalación paso a paso

### Paso 1 — Clona el repositorio

```bash
git clone https://github.com/mariome93/ai-content-pipeline.git
cd ai-content-pipeline
```

### Paso 2 — Crea un entorno virtual (recomendado)

**Mac / Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

### Paso 3 — Instala las dependencias

```bash
pip install google-genai
```

### Paso 4 — Obtén tu API key de Gemini (gratis)

1. Ve a [aistudio.google.com](https://aistudio.google.com)
2. Inicia sesión con tu cuenta de Google
3. Clic en **"Get API key"** → **"Create API key"**
4. Copia la key (empieza con `AIza...`)

> No necesitas tarjeta de crédito. El plan gratuito incluye 1,500 requests/día.

### Paso 5 — Corre el pipeline

**Con el archivo de ejemplo incluido:**
```bash
python pipeline.py --input ejemplo_input.txt --key TU_API_KEY
```

**Con tu propio archivo de texto:**
```bash
python pipeline.py --input mi_articulo.txt --key TU_API_KEY
```

**Con texto directo desde la terminal:**
```bash
python pipeline.py --text "Pega aquí tu artículo o email..." --key TU_API_KEY
```

**Guardando el JSON en disco:**
```bash
python pipeline.py --input mi_articulo.txt --key TU_API_KEY --save
```

También puedes exportar la key como variable de entorno para no escribirla cada vez:

**Mac / Linux:**
```bash
export GEMINI_API_KEY="TU_API_KEY"
python pipeline.py --input mi_articulo.txt
```

**Windows:**
```bash
set GEMINI_API_KEY=TU_API_KEY
python pipeline.py --input mi_articulo.txt
```

---

## 📤 Ejemplo de output JSON

```json
{
  "metadata": {
    "processed_at": "2026-05-15T10:30:00Z",
    "word_count": 187,
    "language": "es"
  },
  "slack_summary": {
    "title": "Claude 3.5 supera a GPT-4o en benchmarks clave",
    "body": "• Resuelve 64% de SWE-Bench\n• 2x más rápido que Opus\n• 80% más barato para empresas",
    "emoji": "🚀",
    "urgency": "high"
  },
  "linkedin_post": {
    "hook": "La IA ya escribe mejor código que muchos devs. Los datos lo confirman.",
    "body": "Anthropic acaba de publicar resultados que cambian la conversación...",
    "cta": "¿Tu empresa ya está evaluando cómo integrar esto en su flujo de trabajo?",
    "hashtags": ["#AI", "#Automatización", "#LLM", "#Tech", "#Productividad"],
    "estimated_reach": "high"
  },
  "sentiment_analysis": {
    "overall_score": 0.78,
    "label": "positivo",
    "confidence": 0.92,
    "emotions": {
      "joy": 0.72,
      "trust": 0.85,
      "anticipation": 0.90,
      "fear": 0.18,
      "surprise": 0.45
    },
    "key_topics": ["inteligencia artificial", "productividad", "competencia tecnológica"],
    "tone": "técnico",
    "recommendations": "Añadir un dato concreto de impacto económico reforzaría la credibilidad."
  }
}
```

---

## 📁 Estructura del proyecto

```
ai-content-pipeline/
├── pipeline.py          ← Script principal
├── ejemplo_input.txt    ← Artículo de prueba incluido
├── outputs/             ← JSONs generados (se crea automáticamente con --save)
├── requirements.txt
└── README.md
```

---

## 📦 Dependencias

| Librería | Uso |
|---|---|
| `google-genai` | Llamadas a Gemini (SDK oficial nuevo) |

> ⚠️ Usa `google-genai` (SDK nuevo), **no** `google-generativeai` (deprecated).

---

## 🔌 Integración con Make.com / n8n

El JSON de salida está diseñado para conectarse directamente a flujos de automatización:

**Make.com:** HTTP Request → Parse JSON → mapea campos a Slack, LinkedIn, Google Sheets.

**n8n:** Nodo "Execute Command" → "JSON Parse" → nodos de Slack / LinkedIn / Notion.

```
[Trigger: nuevo artículo / email]
          ↓
[Ejecutar pipeline.py]
          ↓
[Parsear JSON output]
          ↓
[Slack]  +  [LinkedIn]  +  [Sheets]
```

---

## ⚠️ Límites del plan gratuito

| Modelo | Requests/día | Requests/minuto |
|---|---|---|
| gemini-2.0-flash | 1,500 | 15 |

Si ves un error `429 RESOURCE_EXHAUSTED`, espera unos minutos. El límite se resetea automáticamente.

---

## 🤝 Parte de mi portafolio AI

- 🔗 [ai-rag-agent](https://github.com/mariome93/ai-rag-agent) — Chatbot con RAG sobre PDFs
- 🔗 [ai-brand-auditor](https://github.com/mariome93/ai-brand-auditor) — Auditor de contenido por IA

---

*Desarrollado por [@mariome93](https://github.com/mariome93)*
