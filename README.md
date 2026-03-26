# NeuralHoop

Aplicación web que analiza equipos de la NBA en tiempo real y predice resultados de partidos usando inteligencia artificial. Combina datos en vivo de ESPN con análisis generado por un LLM para evaluar las probabilidades de campeonato de cada equipo.

## Que hace

- **Análisis de equipo**: ingresa el nombre de cualquier equipo de la NBA y obtén un análisis completo: estadísticas de la temporada, forma reciente, jugadores clave, lesiones, rating ofensivo/defensivo y una predicción de sus chances de campeonato.
- **Predicción de partidos del día**: consulta los juegos de hoy (o cualquier fecha) con predicciones de ganador para cada enfrentamiento, incluyendo verificación de resultados cuando los partidos ya terminaron.
- **Datos enriquecidos con IA**: el modelo complementa los datos de ESPN con contexto avanzado: All-Stars, candidatos al MVP, movimientos del trade deadline y narrativa de la temporada.

## Tecnologías

**Backend**

- Python 3.12+
- [FastAPI](https://fastapi.tiangolo.com/) — API REST + servidor del frontend
- [httpx](https://www.python-httpx.org/) — cliente HTTP async para consumir la API de ESPN
- [OpenAI SDK](https://github.com/openai/openai-python) — análisis y enriquecimiento de datos con LLM
- ESPN Public API — fuente de datos de equipos, standings, estadísticas y scoreboard

**Frontend**

- [Vue 3](https://vuejs.org/) — framework reactivo
- [Vite](https://vitejs.dev/) — bundler y servidor de desarrollo
- [Chart.js](https://www.chartjs.org/) + [vue-chartjs](https://vue-chartjs.org/) — gráficos radar y visualizaciones

## Estructura del proyecto

```
nba-oracle/
├── backend/
│   ├── main.py          # API FastAPI + rutas
│   ├── scraper.py       # Scraping de datos ESPN
│   ├── ai_data.py       # Enriquecimiento de datos con IA
│   ├── analyzer.py      # Análisis de campeonato con IA
│   ├── predictor.py     # Predicción de partidos con IA
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/  # RadarChart, ProbabilityRing
│   │   └── views/       # LoadingView, ResultsView
│   └── dist/            # Build generado por Vite
├── screenshots/         # Capturas de la aplicación
└── .env                 # Variables de entorno (no incluido en el repo)
```

## Requisitos previos

- Python 3.12+
- Node.js 18+
- Una API key de OpenAI

## Instalación y ejecución

### 1. Clonar el repositorio

```bash
git clone <url-del-repo>
cd nba-oracle
```

### 2. Configurar variables de entorno

Crea un archivo `.env` en la raíz del proyecto:

```env
OPENAI_API_KEY=tu_api_key_aqui
```

### 3. Instalar dependencias del backend

```bash
pip install -r backend/requirements.txt
```

### 4. Instalar dependencias y compilar el frontend

```bash
cd frontend
npm install
npm run build
cd ..
```

### 5. Iniciar el servidor

```bash
uvicorn backend.main:app --reload
```

## Endpoints de la API

| Método | Ruta                         | Descripción                    |
| ------ | ---------------------------- | ------------------------------ |
| `GET`  | `/`                          | Frontend de la aplicación      |
| `GET`  | `/teams`                     | Lista todos los equipos NBA    |
| `GET`  | `/games/today?date=YYYYMMDD` | Juegos y predicciones del día  |
| `POST` | `/analyze`                   | Análisis completo de un equipo |

### Ejemplo de análisis

```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"team": "Boston Celtics"}'
```

![HOME](screenshots/Home.jpeg)

![PREDICTION GAME](screenshots/PreditionGame.png)

![PREDICTION CHAMPION](screenshots/PreditionChampion.png)
