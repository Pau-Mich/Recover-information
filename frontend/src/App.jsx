// src/App.jsx
import { useState } from "react";

const IR_MODELS = [
  { value: "booleano", label: "Booleano" },
  { value: "vsm", label: "Vectorial" },
  { value: "probabilistico", label: "Probabilístico" },
  { value: "bm25", label: "BM25" }
];
// arreglo de las opciones para el modelo de busqueda

const STEMMERS = [
  { value: "snowball", label: "Snowball" },
  { value: "porter", label: "Porter" },
  { value: "krovetz", label: "Krovetz" },
];
// arreglo de las opciones para aplicar stemming

function App() {
  const [query, setQuery] = useState("");
  const [irModel, setIrModel] = useState("booleano");
  const [useStemming, setUseStemming] = useState(false);
  const [stemmer, setStemmer] = useState("snowball");
  // estados de respuesta
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setResult("");
    // antes de recibir la respuesta a la petición se aplica alguno de estos estados
    try {
      // TODO: cambia esta URL por la de tu backend Django
      const res = await fetch("http://127.0.0.1:8000/api/search/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query,
          ir_model: irModel,
          use_stemming: useStemming,
          stemmer,
        }),
      });

      if (!res.ok) {
        throw new Error(`Error ${res.status}`);
      }

      const data = await res.json();
      // Ajusta esto al formato real de tu API
      setResult(JSON.stringify(data, null, 2));
    } catch (err) {
      console.error(err);
      setError("Ocurrió un error al consultar el backend.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-slate-100 flex items-center justify-center px-4 py-10">
      <div className="flex w-full max-w-6xl gap-8 items-start px-2">
        <div className="w-full max-w-4xl rounded-3xl bg-slate-900/90 shadow-2xl ring-1 ring-slate-800/80 backdrop-blur-md">
          <div className="border-b border-slate-800 px-6 pt-6 pb-4">
            <h1 className="text-center text-2xl font-semibold tracking-tight text-amber-300">
              Recuperación de Información
            </h1>
            <p className="mt-2 text-center text-sm text-slate-400">
              Prueba diferentes modelos de IR y técnicas de stemming sobre tu
              consulta.
            </p>
          </div>

          <form
            onSubmit={handleSubmit}
            className="grid gap-6 px-6 py-6 md:grid-cols-2"
          >
            {/* Columna izquierda: texto de entrada */}
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-200 mb-1">
                  Ingrese texto:
                </label>
                <textarea
                  rows={5}
                  className="w-full rounded-2xl border border-slate-700 bg-slate-900/70 px-3 py-2 text-sm text-slate-100 placeholder:text-slate-500 shadow-inner focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sky-500 focus-visible:ring-offset-2 focus-visible:ring-offset-slate-900"
                  placeholder="Escribe tu consulta, por ejemplo: misery AND novel NOT movie"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                />
              </div>

              <div className="flex items-center justify-between rounded-2xl border border-slate-800 bg-slate-900/80 px-4 py-3">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-400">
                    Configuración actual
                  </p>
                  <p className="text-xs text-slate-300">
                    {irModel.toUpperCase()} •{" "}
                    {useStemming ? `Stemming: ${stemmer}` : "Sin stemming"}
                  </p>
                </div>
              </div>
            </div>

            {/* Columna derecha: opciones */}
            <div className="space-y-4">
              {/* Modelo de IR */}
              <div>
                <label className="block text-sm font-medium text-slate-200 mb-1">
                  Elige el modelo de IR:
                </label>
                <select
                  className="mt-1 block w-full rounded-2xl border border-slate-700 bg-slate-900/70 px-3 py-2 text-sm text-slate-100 shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sky-500 focus-visible:ring-offset-2 focus-visible:ring-offset-slate-900"
                  value={irModel}
                  onChange={(e) => setIrModel(e.target.value)}
                >
                  {IR_MODELS.map((model) => (
                    <option key={model.value} value={model.value}>
                      {model.label}
                    </option>
                  ))}
                </select>
              </div>

              {/* Toggle de stemming */}
              <div>
                <span className="block text-sm font-medium text-slate-200 mb-1">
                  ¿Utilizar Stemming?
                </span>
                <div className="inline-flex rounded-full bg-slate-800/70 p-1">
                  <button
                    type="button"
                    onClick={() => setUseStemming(false)}
                    className={`px-4 py-1.5 text-xs font-medium rounded-full transition
                      ${!useStemming
                        ? "bg-slate-950 text-slate-100 shadow-md"
                        : "text-slate-400 hover:text-slate-100"
                      }`}
                  >
                    No
                  </button>
                  <button
                    type="button"
                    onClick={() => setUseStemming(true)}
                    className={`px-4 py-1.5 text-xs font-medium rounded-full transition
                      ${useStemming
                        ? "bg-sky-500 text-slate-950 shadow-md"
                        : "text-slate-400 hover:text-slate-100"
                      }`}
                  >
                    Sí
                  </button>
                </div>
              </div>

              {/* Modelo de stemming */}
              <div className={useStemming ? "opacity-100" : "opacity-40"}>
                <label className="block text-sm font-medium text-slate-200 mb-1">
                  Elige el modelo de Stemming:
                </label>
                <select
                  className="mt-1 block w-full rounded-2xl border border-slate-700 bg-slate-900/70 px-3 py-2 text-sm text-slate-100 shadow-sm focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-sky-500 focus-visible:ring-offset-2 focus-visible:ring-offset-slate-900 disabled:cursor-not-allowed disabled:bg-slate-900/40"
                  value={stemmer}
                  onChange={(e) => setStemmer(e.target.value)}
                  disabled={!useStemming}
                >
                  {STEMMERS.map((s) => (
                    <option key={s.value} value={s.value}>
                      {s.label}
                    </option>
                  ))}
                </select>
              </div>

              {/* Botón */}
              <div className="pt-2">
                <button
                  type="submit"
                  disabled={loading || !query.trim()}
                  className="w-full rounded-2xl bg-sky-500 px-4 py-2.5 text-sm font-semibold text-slate-950 shadow-lg shadow-sky-500/30 transition hover:bg-sky-400 disabled:cursor-not-allowed disabled:bg-slate-700 disabled:text-slate-300"
                >
                  {loading ? "Buscando..." : "Buscar"}
                </button>
              </div>
            </div>
          </form>

          {/* Resultados */}
          <div className="px-6 pb-6">
            <h2 className="text-sm font-semibold text-slate-200 mb-2">
              Resultados:
            </h2>

            <div className="rounded-2xl border border-slate-800 bg-slate-950/90 px-4 py-3 min-h-[140px] font-mono text-xs text-slate-100 overflow-auto">
              {error && (
                <p className="text-red-400">
                  {error}
                </p>
              )}
              {!error && !result && (
                <p className="text-slate-500">
                  Ejecuta una consulta para ver los resultados aquí.
                </p>
              )}
              {!error && result && <pre>{result}</pre>}
            </div>
          </div>
        </div>
        <aside className="hidden md:block md:w-1/3 rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
          <h3 className="text-sm font-semibold text-amber-300 mb-3">Lista de nombres de las  páginas</h3>
          <ul className="space-y-2 text-sm text-slate-200">
            <li className="rounded px-3 py-2 bg-slate-800/60">1. Stephen King </li>
            <li className="rounded px-3 py-2 bg-slate-800/60">2. John Katzenbach </li>
            <li className="rounded px-3 py-2 bg-slate-800/60">3. Virginia Woolf </li>
            <li className="rounded px-3 py-2 bg-slate-800/60">4. H. P. Lovecraft </li>
            <li className="rounded px-3 py-2 bg-slate-800/60">5. John Boyne </li>
            <li className="rounded px-3 py-2 bg-slate-800/60">6. Neil Gaiman </li>
           Desarrollado por: <br></br> <br></br> <br></br>Paulina Michelle Rivera Castillo   <br></br>  Joana Huerta Ramírez   <br></br>   Oscar Ahuatzi Corona
          </ul>
        </aside>
      </div>
    </div>
  );
}

export default App;
