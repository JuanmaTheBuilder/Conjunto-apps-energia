// Configuración de los 3 proyectos que muestra el portal.
// `app` es la ruta donde Vercel sirve cada app de Streamlit (ver vercel.json). Debe coincidir
// con --server.baseUrlPath del Dockerfile de la app. Vacío = muestra un aviso en lugar de la app.
window.PROYECTOS = [
  {
    id: "matriz",
    paso: "01",
    titulo: "Matriz energética de Colombia",
    corto: "Matriz energética",
    pregunta: "¿De dónde sale la energía del país, cuánta se consume y a qué precio?",
    resumen:
      "Dashboard con datos públicos y reales de XM, el operador del sistema eléctrico colombiano: generación por tipo de fuente, demanda comercial frente a real y precio horario de bolsa, para el rango de fechas que elijas.",
    datos: "Datos reales de la API pública de XM (se consultan en vivo).",
    simulado: false,
    cifras: [
      { valor: "3", texto: "vistas: generación, demanda y precio" },
      { valor: "8", texto: "categorías de fuente (hidráulica, gas, solar…)" },
      { valor: "en vivo", texto: "consulta a XM con caché por mes" },
    ],
    pasos: [
      "Descarga las series horarias de XM (máximo 31 días por consulta) y las guarda en caché.",
      "Clasifica cada planta por su fuente de energía y suma la generación por día.",
      "Calcula los indicadores: energía total, % renovable, fuente dominante, hora pico y precio promedio.",
    ],
    tecnologia: ["Python", "Streamlit", "pandas", "Plotly", "API de XM"],
    app: "/apps/matriz/",
    repo: "https://github.com/JuanmaTheBuilder/Conjunto-apps-energia/tree/main/apps/matriz",
  },
  {
    id: "pronostico",
    paso: "02",
    titulo: "Pronóstico solar a 24–72 h",
    corto: "Pronóstico solar",
    pregunta: "¿Cuánta energía producirá una planta solar en los próximos 3 días?",
    resumen:
      "Modelo de Gradient Boosting que estima la producción de una planta de 100 kW en Medellín a partir del pronóstico del clima, y la compara con la regla más simple: «mañana igual que hoy».",
    datos: "Clima real de Open-Meteo (1 año horario); la producción de la planta es SIMULADA con pvlib.",
    simulado: true,
    cifras: [
      { valor: "3,0 kW", texto: "error medio (MAE) a 24 h" },
      { valor: "10,1 kW", texto: "error de la línea base a 24 h" },
      { valor: "−70 %", texto: "menos error que la línea base a 24 h" },
    ],
    pasos: [
      "Toma un año de clima horario de Medellín (radiación, nubosidad, temperatura).",
      "Simula la producción de la planta con pvlib y entrena un modelo con el 80 % inicial de los días.",
      "Pronostica a 24, 48 y 72 h con un clima con error creciente y lo evalúa en el 20 % final.",
    ],
    tecnologia: ["Python", "scikit-learn", "pvlib", "Open-Meteo", "Streamlit"],
    app: "/apps/pronostico/",
    repo: "https://github.com/JuanmaTheBuilder/Conjunto-apps-energia/tree/main/apps/pronostico",
  },
  {
    id: "detector",
    paso: "03",
    titulo: "Detector de fallas y anomalías",
    corto: "Detector de fallas",
    pregunta: "¿La planta está produciendo lo que debería, o algo está fallando?",
    resumen:
      "Compara la producción esperada de una planta solar con la medida y marca las horas anómalas. Se prueban dos métodos sobre cuatro fallas conocidas: suciedad, sombra parcial, inversor caído y sensor trabado.",
    datos: "Todos los datos son SIMULADOS (planta de 100 kW en Medellín, 90 días horarios).",
    simulado: true,
    cifras: [
      { valor: "0,462", texto: "F1 global del método de residuo" },
      { valor: "0", texto: "falsas alarmas del método de residuo" },
      { valor: "100 %", texto: "de sombras e inversor caído detectados" },
    ],
    pasos: [
      "Simula la producción esperada con pvlib e inyecta fallas en fechas conocidas.",
      "Método A: marca anomalía si la medida se aleja más de ~10 % de lo esperado.",
      "Método B: un Isolation Forest marca las combinaciones de valores más raras; ambos se evalúan con precisión, recall y F1.",
    ],
    tecnologia: ["Python", "pvlib", "scikit-learn", "Isolation Forest", "Streamlit"],
    app: "/apps/detector/",
    repo: "https://github.com/JuanmaTheBuilder/Conjunto-apps-energia/tree/main/apps/detector",
  },
];
