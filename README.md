# **📚 Sistema de Recuperación de Información**

Un sistema completo de Recuperación de Información que implementa múltiples modelos de búsqueda y algoritmos de stemming en español.

## **🚀 Características**

### **🤖 Modelos de Búsqueda Implementados**
- **🔍 Booleano** - Búsqueda con operadores lógicos (AND, OR, NOT)
- **📊 Vectorial (VSM)** - Modelo de espacio vectorial con TF-IDF
- **🎯 Probabilístico** - Modelo basado en probabilidades de relevancia
- **📈 BM25** - Algoritmo de ranking avanzado

### **🔤 Algoritmos de Stemming**
- **❄️ Snowball** - Algoritmo completo para español
- **⚙️ Porter** - Stemmer clásico adaptado al español
- **📖 Krovetz** - Stemmer basado en diccionario

### **🛠️ Tecnologías**
- **Backend**: Django REST Framework
- **Frontend**: React + Vite + Tailwind CSS
- **Lenguaje**: Python 3.x + JavaScript

## **📋 Requisitos Previos**

- Python 3.8+
- Node.js 16+
- Git

## **⚡ Instalación Rápida**

### **1. Clonar el Repositorio**
```bash
git clone https://github.com/Pau-Mich/Recuperaci-n-de-informaci-n.git
cd Recuperaci-n-de-informaci-n
```

### **2. Configurar Backend (Django)**
```bash
# Navegar al directorio del backend
cd backend

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar migraciones
python manage.py migrate

# Ejecutar servidor de desarrollo
python manage.py runserver
```

### **3. Configurar Frontend (React)**
```bash
# En una nueva terminal, navegar al directorio del frontend
cd frontend

# Instalar dependencias
npm install

# Ejecutar servidor de desarrollo
npm run dev
```

## **🎯 Uso del Sistema**

### **Interfaz Web**
1. Abrir http://localhost:5173 en el navegador
2. Ingresar consulta en el campo de texto
3. Seleccionar modelo de búsqueda
4. Configurar opciones de stemming
5. Hacer clic en "Buscar"

### **Ejemplos de Consultas**
- **Booleano**: `novela AND terror NOT película`
- **Vectorial**: `historia de misterio y suspenso`
- **Probabilístico**: `autor contemporáneo literatura`
- **BM25**: `ciencia ficción moderna`

## **📁 Estructura del Proyecto**

```
Recuperaci-n-de-informaci-n/
├── backend/                 # API Django
│   ├── api/
│   │   ├── ri_core.py      # Lógica de modelos de RI
│   │   ├── ri_data.py      # Carga de corpus e índice
│   │   └── views.py        # Endpoints de la API
│   ├── corpus/             # Documentos de texto
│   └── manage.py
├── frontend/               # Aplicación React
│   ├── src/
│   │   └── App.jsx         # Interfaz principal
│   └── package.json
└── README.md
```

## **📚 Corpus Incluido**

El sistema incluye 6 documentos sobre autores literarios:
1. **Stephen King** - Maestro del terror contemporáneo
2. **John Katzenbach** - Novelista de thriller psicológico
3. **Virginia Woolf** - Pionera de la literatura modernista
4. **H. P. Lovecraft** - Creador del horror cósmico
5. **John Boyne** - Novelista histórico contemporáneo
6. **Neil Gaiman** - Escritor de fantasía moderna

## **🔧 API Endpoints**

### **POST /api/search/**
```json
{
  "query": "novela terror",
  "ir_model": "vsm",
  "use_stemming": true,
  "stemmer": "porter"
}
```

**Respuesta:**
```json
{
  "query": "novela terror",
  "model": "vsm",
  "use_stemming": true,
  "stemmer": "porter",
  "results": [
    {"doc_id": 1, "score": 0.85},
    {"doc_id": 4, "score": 0.72}
  ]
}
```

## **🎓 Modelos Implementados**

### **Booleano**
- Operadores: AND, OR, NOT
- Búsqueda exacta por términos
- Resultados binarios (presente/ausente)

### **Vectorial (VSM)**
- Pesos TF-IDF
- Similitud del coseno
- Scores normalizados [0, 1]

### **Probabilístico**
- Modelo de independencia binaria
- Estimación de probabilidades
- Scores en escala logarítmica

### **BM25**
- Fórmula de ranking mejorada
- Considera longitud de documentos
- Robustez para términos frecuentes

## **🔄 Flujo de Procesamiento**

1. **Tokenización** - División y limpieza de texto
2. **Stemming** (opcional) - Reducción a raíces
3. **Indexación** - Construcción de índice invertido
4. **Búsqueda** - Aplicación del modelo seleccionado
5. **Ranking** - Ordenamiento por relevancia

## **👥 Desarrolladores**

- **Paulina Michelle Rivera Castillo**
- **Joana Huerta Ramírez**  
- **Oscar Ahuatzi Corona**

## **📄 Licencia**

Este proyecto es de uso académico para fines educativos.

---

**¿Problemas?** Revisa que ambos servidores (backend en puerto 8000 y frontend en puerto 5173) estén ejecutándose correctamente.
