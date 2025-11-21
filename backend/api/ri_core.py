# api/ri_core.py

import math
import re
from collections import Counter
from typing import Dict, List, Tuple, Set, Callable, Optional

# Tipos para que sea más claro
DocumentoID = int
Corpus = Dict[DocumentoID, str]
IndiceInvertido = Dict[str, Set[DocumentoID]]


# ============ UTILIDADES BÁSICAS ============

def tokenizar(texto: str) -> List[str]:
    """Tokenización sencilla con limpieza básica."""
    texto = re.sub(r'[^\w\s]', ' ', texto.lower())
    return [token for token in texto.split() if token.strip()]


def get_stemmer(nombre: Optional[str]) -> Optional[Callable[[str], str]]:
    """
    Devuelve la función de stemming según el nombre.
    """
    if not nombre:
        return None

    nombre = nombre.lower()
    
    # Crear instancias de los stemmers
    if nombre == "porter":
        stemmer_instance = PorterStemmerSpanish()
        return stemmer_instance.stem
    elif nombre == "krovetz":
        diccionario = cargar_diccionario_krovetz()
        stemmer_instance = KrovetzStemmerSpanish(diccionario)
        return stemmer_instance.stem
    elif nombre == "snowball":
        stemmer_instance = SnowBallStemmerSpanish()
        return stemmer_instance.stem
    else:
        return None


def cargar_diccionario_krovetz() -> Set[str]:
    """Carga un diccionario básico para Krovetz"""
    return {
        "novela", "pelicula", "libro", "horror", "terror", "cuento", "autor", "escritor", 
        "animación", "publicación", "fantasía", "ficción", "drama", "misterio", "suspenso", 
        "biografía", "historia", "literatura", "narrativa", "ensayo", "poesía", "romance", 
        "aventura", "clásico", "moderno", "contemporáneo", "crimen", "thriller", 
        "ficción científica", "realismo mágico", "cuento corto", "novela gráfica", 
        "adaptación", "bestseller", "premio literario", "editorial", "reseña", 
        "crítica literaria", "personaje", "trama", "ambientación", "diálogo", "estilo", 
        "tema", "motivo", "simbolismo", "metáfora", "alegoría", "narrador", 
        "punto de vista", "estructura", "capítulo", "epílogo", "prólogo", "dedicatoria", 
        "índice", "glosario", "bibliografía"
    }


def aplicar_stemming(tokens: List[str], stemmer: Optional[Callable[[str], str]]) -> List[str]:
    if stemmer is None:
        return tokens
    try:
        return [stemmer(t) for t in tokens if t.strip()]
    except Exception as e:
        print(f"Error en stemming: {e}")
        return tokens


# ============ MODELO BOOLEANO CORREGIDO ============

def modelo_bool(consulta: str, indice_invertido: IndiceInvertido) -> Set[DocumentoID]:
    """
    Implementación corregida del modelo booleano.
    Maneja consultas simples con AND, OR, NOT.
    """
    tokens = [token.lower() for token in consulta.split()]
    
    # Si no hay operadores, unión de términos
    if not any(op in tokens for op in ["and", "or", "not"]):
        resultado = set()
        for termino in tokens:
            if termino in indice_invertido:
                resultado |= indice_invertido[termino]
        return resultado
    
    # Evaluación con operadores básicos
    resultado = set()
    i = 0
    operador = None
    
    # Obtener todos los documentos posibles
    todos_docs = set()
    for docs in indice_invertido.values():
        todos_docs |= docs
    
    while i < len(tokens):
        token = tokens[i]
        
        if token in ["and", "or", "not"]:
            operador = token
            i += 1
            continue
        
        # Procesar término actual
        docs_termino = indice_invertido.get(token, set())
        
        if operador is None:
            # Primer término
            resultado = docs_termino
        elif operador == "and":
            resultado = resultado & docs_termino
        elif operador == "or":
            resultado = resultado | docs_termino
        elif operador == "not":
            resultado = resultado - docs_termino
        
        operador = None
        i += 1
    
    return resultado


# ============ VSM CORREGIDO ============

class VSM_Model:
    """Implementación eficiente del modelo VSM con precomputación"""
    
    def __init__(self, documentos: Corpus):
        self.documentos = documentos
        self.corpus_tokens = self._preprocess_corpus()
        self.idf = self._calcular_idf()
        self.tfidf_vectors = self._precompute_tfidf_vectors()
    
    def _preprocess_corpus(self) -> Dict[DocumentoID, List[str]]:
        return {doc_id: tokenizar(texto) for doc_id, texto in self.documentos.items()}
    
    def _calcular_idf(self) -> Dict[str, float]:
        N = len(self.corpus_tokens)
        doc_freq = {}
        
        for doc_tokens in self.corpus_tokens.values():
            for term in set(doc_tokens):
                doc_freq[term] = doc_freq.get(term, 0) + 1
        
        return {term: math.log(N / (df + 1e-10)) + 1 for term, df in doc_freq.items()}
    
    def _calcular_tfidf_documento(self, documento: List[str]) -> Dict[str, float]:
        if not documento:
            return {}
            
        tf = Counter(documento)
        vector = {}
        doc_length = len(documento)
        
        for term, freq in tf.items():
            tf_val = freq / doc_length
            idf_val = self.idf.get(term, 0.0)
            vector[term] = tf_val * idf_val
            
        return vector
    
    def _precompute_tfidf_vectors(self) -> Dict[DocumentoID, Dict[str, float]]:
        return {doc_id: self._calcular_tfidf_documento(tokens) 
                for doc_id, tokens in self.corpus_tokens.items()}
    
    def buscar(self, consulta: str) -> List[Tuple[DocumentoID, float]]:
        consulta_tokens = tokenizar(consulta)
        if not consulta_tokens:
            return []
            
        tfidf_consulta = self._calcular_tfidf_documento(consulta_tokens)
        
        similitudes = {}
        for doc_id, vector_doc in self.tfidf_vectors.items():
            similitud = self._similitud_coseno(vector_doc, tfidf_consulta)
            # Verificar que la similitud esté en [0, 1]
            if similitud < 0 or similitud > 1:
                similitud = max(0.0, min(1.0, similitud))
            similitudes[doc_id] = similitud
        
        return sorted(similitudes.items(), key=lambda x: x[1], reverse=True)
    
    def _similitud_coseno(self, v1: Dict[str, float], v2: Dict[str, float]) -> float:
        if not v1 or not v2:
            return 0.0
            
        palabras_comunes = set(v1.keys()) & set(v2.keys())
        producto_punto = sum(v1[p] * v2[p] for p in palabras_comunes)
        
        norma_v1 = math.sqrt(sum(val ** 2 for val in v1.values()))
        norma_v2 = math.sqrt(sum(val ** 2 for val in v2.values()))
        
        if norma_v1 == 0 or norma_v2 == 0:
            return 0.0
        
        similitud = producto_punto / (norma_v1 * norma_v2)
        return similitud


def VSM(consulta: str, documentos: Corpus) -> List[Tuple[DocumentoID, float]]:
    """Wrapper para mantener compatibilidad"""
    model = VSM_Model(documentos)
    return model.buscar(consulta)


# ============ MODELO PROBABILÍSTICO CORREGIDO ============

def MPB(consulta: str, documentos: Corpus) -> List[Tuple[DocumentoID, float]]:
    """
    Modelo probabilístico corregido usando Binary Independence Model.
    Devuelve log-odds scores (pueden ser cualquier valor real).
    """
    consulta_tokens = tokenizar(consulta)
    if not consulta_tokens:
        return []
    
    corpus_tokens = {doc_id: tokenizar(texto) for doc_id, texto in documentos.items()}
    
    N = len(corpus_tokens)
    if N == 0:
        return []
    
    # Calcular frecuencia de documentos para cada término
    doc_freq = {}
    for doc_tokens in corpus_tokens.values():
        for term in set(doc_tokens):
            doc_freq[term] = doc_freq.get(term, 0) + 1
    
    # Parámetros de suavizado
    alpha = 0.5
    
    scores = {}
    for doc_id, doc_tokens in corpus_tokens.items():
        score = 0.0
        doc_terms = set(doc_tokens)
        
        for term in consulta_tokens:
            # Estimaciones de probabilidades con suavizado
            if term in doc_terms:
                # Término presente en documento
                p_term_relevant = (doc_freq.get(term, 0) + alpha) / (N + 2 * alpha)
                p_term_not_relevant = (N - doc_freq.get(term, 0) + alpha) / (N + 2 * alpha)
            else:
                # Término ausente en documento
                p_term_relevant = alpha / (N + 2 * alpha)
                p_term_not_relevant = (N - alpha) / (N + 2 * alpha)
            
            # Evitar división por cero y log(0)
            if p_term_relevant > 0 and p_term_not_relevant > 0:
                odds_ratio = p_term_relevant / p_term_not_relevant
                score += math.log(odds_ratio)
        
        scores[doc_id] = score
    
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


# ============ BM25 CORREGIDO ============

def calcular_idf_bm25(corpus: List[List[str]]) -> Dict[str, float]:
    """IDF corregido para BM25"""
    N = len(corpus)
    if N == 0:
        return {}
        
    doc_freq = {}
    for doc in corpus:
        for termino in set(doc):
            doc_freq[termino] = doc_freq.get(termino, 0) + 1

    # Fórmula BM25 corregida
    idf = {}
    for termino, df in doc_freq.items():
        idf[termino] = math.log((N - df + 0.5) / (df + 0.5) + 1)
    
    return idf


def calcular_longitud_promedio(corpus: List[List[str]]) -> float:
    """Calcula la longitud promedio de documentos"""
    if not corpus:
        return 0.0
    longitudes = [len(doc) for doc in corpus]
    return sum(longitudes) / len(longitudes)


def BM25(consulta: str, documentos: Corpus) -> List[Tuple[DocumentoID, float]]:
    """Implementación corregida de BM25"""
    consulta_tokens = tokenizar(consulta)
    if not consulta_tokens:
        return []
    
    corpus_tokens = {doc_id: tokenizar(texto) for doc_id, texto in documentos.items()}
    
    if not corpus_tokens:
        return []
    
    # Precomputar valores necesarios
    lista_corpus = list(corpus_tokens.values())
    idf = calcular_idf_bm25(lista_corpus)
    longitud_promedio = calcular_longitud_promedio(lista_corpus)
    
    # Parámetros BM25 (valores típicos)
    k1 = 1.2
    b = 0.75
    
    scores = {}
    for doc_id, doc_tokens in corpus_tokens.items():
        score = 0.0
        longitud_doc = len(doc_tokens)
        
        for termino in consulta_tokens:
            if termino not in idf:
                continue
                
            # Frecuencia del término en el documento
            freq = doc_tokens.count(termino)
            
            # Componente TF normalizado
            tf_normalizado = (freq * (k1 + 1)) / (freq + k1 * (1 - b + b * (longitud_doc / longitud_promedio)))
            
            # Score BM25 para este término
            score += idf[termino] * tf_normalizado
        
        scores[doc_id] = score
    
    return sorted(scores.items(), key=lambda x: x[1], reverse=True)


# ============ ALGORITMOS DE STEMMING ============

# Krovetz Stemmer
class KrovetzStemmerSpanish:
    def __init__(self, diccionario):
        self.diccionario = diccionario

    def stem(self, word):
        word = word.lower()

        # Paso 1: Verificar si la palabra está en el diccionario
        if word in self.diccionario:
            return word

        # Paso 2: Intentar eliminar sufijos plurales y terminaciones verbales
        posibles_sufijos = {"es":"", "s":"",  
                            "ando":["ar","er","ir"], 
                            "iendo":["ar","er","ir"], 
                            "ado":["ar","er","ir"], 
                            "ido":["ar","er","ir"]}
        for sufijo,reemplazo in posibles_sufijos.items():
            if word.endswith(sufijo):
                palabra_base = word[:-len(sufijo)]
                if palabra_base in self.diccionario:
                    return palabra_base
                for reemplazar in reemplazo:
                    if palabra_base + reemplazar in self.diccionario:
                        return palabra_base + reemplazar

        # Paso 3: Aplicar transformaciones condicionales para sufijos comunes
        transformaciones = {
            "ción": "cion", "mente": "", "anza": "", "idad": "", "al": "",
            "able": ["ar","er","ir"], "ible": ["ar","er","ir"]
        }
        for sufijo, reemplazo in transformaciones.items():
            if word.endswith(sufijo):
                palabra_base = word[:-len(sufijo)]
                if palabra_base in self.diccionario:
                    return palabra_base
                for reemplazar in reemplazo:
                    if palabra_base + reemplazar in self.diccionario:
                        return palabra_base + reemplazar

        return word


# Porter Stemmer
class PorterStemmerSpanish:
    def __init__(self):
        pass

    def stem(self, word):
        word = word.lower()
        if len(word) <= 2:
            return word

        # Paso 1: Eliminar sufijos plurales y verbales
        if word.endswith("es"):
            word = word[:-2]
        elif word.endswith("s") and len(word) > 2:
            word = word[:-1]

        # Paso 1b: Eliminar terminaciones de verbos
        if word.endswith("ando") or word.endswith("endo"):
            word = word[:-4]
        elif word.endswith("ado") or word.endswith("ido"):
            word = word[:-3]
        elif word.endswith("ar") or word.endswith("er") or word.endswith("ir"):
            word = word[:-2]

        # Paso 2: Simplificación de sufijos
        if word.endswith("anza"):
            word = word[:-4]
        elif word.endswith("mente"):  
            word = word[:-5]
        elif word.endswith("idad"):
            word = word[:-4]
        elif word.endswith("ción"):
            word = word[:-4]

        # Paso 3: Eliminar sufijos redundantes
        if word.endswith("ante"):
            word = word[:-4]
        elif word.endswith("able") or word.endswith("ible"):
            word = word[:-4]
        elif word.endswith("ista"):
            word = word[:-4]

        # Paso 4: Normalización final
        if word.endswith("e") and len(word) > 1:
            word = word[:-1]

        return word


# Snowball Stemmer
VOWELS = "aeiouáéíóúü"

def is_vowel(ch: str) -> bool:
    return ch in VOWELS

def remove_accents(word: str) -> str:
    trans = str.maketrans("áéíóúüÁÉÍÓÚÜ", "aeiouuAEIOUU")
    return word.translate(trans)

def mark_regions(word: str):
    n = len(word)
    
    # R1
    r1 = n
    for i in range(1, n):
        if is_vowel(word[i-1]) and not is_vowel(word[i]):
            r1 = i + 1
            break

    # R2
    r2 = n
    for i in range(r1 + 1, n):
        if is_vowel(word[i-1]) and not is_vowel(word[i]):
            r2 = i + 1
            break

    # RV
    rv = n
    if n >= 3:
        if not is_vowel(word[1]):
            for i in range(2, n):
                if is_vowel(word[i]):
                    rv = i + 1
                    break
        elif is_vowel(word[0]) and is_vowel(word[1]):
            for i in range(2, n):
                if not is_vowel(word[i]):
                    rv = i + 1
                    break
        else:
            rv = 3
            if rv > n:
                rv = n
    else:
        rv = n

    return r1, r2, rv

def _longest_suffix_in_region(word: str, suffixes, region_start: int):
    best = None
    for suf in suffixes:
        if word.endswith(suf) and len(word) - len(suf) >= region_start:
            if best is None or len(suf) > len(best):
                best = suf
    return best

def step0_attached_pronoun(word: str) -> str:
    r1, r2, rv = mark_regions(word)
    if rv >= len(word):
        return word

    pronoun_suffixes = [
        "me", "se", "sela", "selo", "selas", "selos",
        "la", "le", "lo", "las", "les", "los", "nos",
    ]
    rv_part = word[rv:]
    candidate = None

    for suf in pronoun_suffixes:
        if rv_part.endswith(suf):
            if candidate is None or len(suf) > len(candidate):
                candidate = suf

    if candidate is None:
        return word

    base = word[:-len(candidate)]
    endings_a = ["iéndo", "ándo", "ár", "ér", "ír"]
    endings_b = ["ando", "iendo", "ar", "er", "ir"]

    if any(base.endswith(e) for e in endings_a):
        base = remove_accents(base)
        return base

    if any(base.endswith(e) for e in endings_b):
        return base

    if base.endswith("yendo") and "u" in base[:-5]:
        return base

    return word

def step1_standard_suffix(word: str):
    r1, r2, rv = mark_regions(word)
    w = word

    group1 = [
        "anza", "anzas", "ico", "ica", "icos", "icas", "ismo", "ismos",
        "able", "ables", "ible", "ibles", "ista", "istas", "oso", "osa", 
        "osos", "osas", "amiento", "amientos", "imiento", "imientos",
    ]
    suf = _longest_suffix_in_region(w, group1, r2)
    if suf:
        w = w[:-len(suf)]
        return w, True

    group2 = [
        "adora", "ador", "ación", "adoras", "adores", "aciones",
        "ante", "antes", "ancia", "ancias", "accion"
    ]
    suf = _longest_suffix_in_region(w, group2, r2)
    if suf:
        w = w[:-len(suf)]
        if w.endswith("ic") and len(w) - 2 >= r2:
            w = w[:-2]
        return w, True

    group3_log = ["logía", "logías"]
    suf = _longest_suffix_in_region(w, group3_log, r2)
    if suf:
        w = w[:-len(suf)] + "log"
        return w, True

    group3_u = ["ución", "uciones", "ucion"]
    suf = _longest_suffix_in_region(w, group3_u, r2)
    if suf:
        w = w[:-len(suf)] + "u"
        return w, True

    group4 = ["encia", "encias"]
    suf = _longest_suffix_in_region(w, group4, r2)
    if suf:
        w = w[:-len(suf)] + "ente"
        return w, True

    if w.endswith("amente") and len(w) - len("amente") >= r1:
        base = w[:-len("amente")]
        if base.endswith("iv") and len(base) - 2 >= r2:
            base = base[:-2]
            if base.endswith("at") and len(base) - 2 >= r2:
                base = base[:-2]
        else:
            for pre in ("os", "ic", "ad"):
                if base.endswith(pre) and len(base) - len(pre) >= r2:
                    base = base[:-len(pre)]
                    break
        w = base
        return w, True

    if w.endswith("mente") and len(w) - len("mente") >= r2:
        base = w[:-len("mente")]
        for pre in ("ante", "able", "ible"):
            if base.endswith(pre) and len(base) - len(pre) >= r2:
                base = base[:-len(pre)]
                break
        w = base
        return w, True

    group7 = ["idad", "idades"]
    suf = _longest_suffix_in_region(w, group7, r2)
    if suf:
        base = w[:-len(suf)]
        for pre in ("abil", "ic", "iv"):
            if base.endswith(pre) and len(base) - len(pre) >= r2:
                base = base[:-len(pre)]
                break
        w = base
        return w, True

    group8 = ["iva", "ivo", "ivas", "ivos"]
    suf = _longest_suffix_in_region(w, group8, r2)
    if suf:
        base = w[:-len(suf)]
        if base.endswith("at") and len(base) - 2 >= r2:
            base = base[:-2]
        w = base
        return w, True

    return w, False

def step2_verb_suffixes(word: str):
    r1, r2, rv = mark_regions(word)
    w = word

    y_suffixes = [
        "yendo","yeron","yamos","yais", "yas","yes","yan","yen",
        "yo","yó","ya","ye",
    ]
    suf = _longest_suffix_in_region(w, y_suffixes, rv)
    if suf:
        idx = len(w) - len(suf)
        if idx > 0 and w[idx - 1] == "u":
            w = w[:-len(suf)]
            return w, True

    group_en = ["en", "es", "éis", "emos"]
    suf = _longest_suffix_in_region(w, group_en, rv)
    if suf:
        base = w[:-len(suf)]
        if base.endswith("gu"):
            base = base[:-1]
        w = base
        return w, True

    suffixes_2b = [
        "arían","arías","arán","arás","aríais","aría","aréis","aríamos","aremos","ará","aré",
        "erían","erías","erán","erás","eríais","ería","eréis","eríamos","eremos","erá","eré",
        "irían","irías","irán","irás","iríais","iría","iréis","iríamos","iremos","irá","iré",
        "aba","ada","ida","ía","ara","iera","ad","ed","id","ase","iese","aste","iste",
        "an","aban","ían","aran","ieran","asen","iesen","aron","ieron",
        "ado","ido","ando","iendo","ió","ar","er","ir","as","abas","adas","idas","ías",
        "aras","ieras","ases","ieses","ís","áis","abais","íais","arais","ierais",
        "aseis","ieseis","asteis","isteis","ados","idos","amos","ábamos","íamos","imos",
        "áramos","iéramos","iésemos","ásemos",
    ]
    suf = _longest_suffix_in_region(w, suffixes_2b, rv)
    if suf:
        w = w[:-len(suf)]
        return w, True

    return w, False

def step3_residual_suffix(word: str) -> str:
    r1, r2, rv = mark_regions(word)
    w = word

    group1 = ["os", "a", "o", "á", "í", "ó"]
    suf = _longest_suffix_in_region(w, group1, rv)
    if suf:
        w = w[:-len(suf)]
        return w

    group2 = ["e", "é", "es"]
    suf = _longest_suffix_in_region(w, group2, rv)
    if suf:
        base = w[:-len(suf)]
        if base.endswith("gu") and len(base) - 1 >= rv:
            base = base[:-1]
        w = base
        return w

    return w

class SnowBallStemmerSpanish:
    def __init__(self):
        pass

    def stem(self, word: str) -> str:
        w = word.lower()
        if len(w) <= 2:
            return remove_accents(w)

        r1, r2, rv = mark_regions(w)
        w = step0_attached_pronoun(w)
        w, changed1 = step1_standard_suffix(w)

        if not changed1:
            w, _ = step2_verb_suffixes(w)

        w = step3_residual_suffix(w)
        w = remove_accents(w)

        return w


# ============ FUNCIÓN GENERAL CORREGIDA ============

def ejecutar_modelo(
    consulta: str,
    modelo_ir: str,
    usar_stemming: bool,
    tipo_stemmer: Optional[str],
    documentos: Corpus,
    indice_invertido: IndiceInvertido,
) -> List[Tuple[DocumentoID, float]]:
    """
    Punto de entrada corregido para la vista de Django.
    """
    
    # Validar entrada
    if not consulta or not consulta.strip():
        return []
    
    # Obtener stemmer si es necesario
    stemmer_func = None
    if usar_stemming and tipo_stemmer:
        stemmer_func = get_stemmer(tipo_stemmer)
    
    # Aplicar stemming a la consulta
    consulta_procesada = consulta
    if stemmer_func:
        tokens_consulta = tokenizar(consulta)
        tokens_stem = aplicar_stemming(tokens_consulta, stemmer_func)
        consulta_procesada = " ".join(tokens_stem)
    
    # Para el modelo booleano, usar índice con stemming si aplica
    if modelo_ir == "booleano" and stemmer_func:
        # Crear índice stemizado temporalmente
        indice_stem = {}
        for term, docs in indice_invertido.items():
            term_stem = stemmer_func(term)
            if term_stem not in indice_stem:
                indice_stem[term_stem] = set()
            indice_stem[term_stem] |= docs
        indice_a_usar = indice_stem
    else:
        indice_a_usar = indice_invertido
    
    # Ejecutar modelo seleccionado
    try:
        if modelo_ir == "booleano":
            docs = modelo_bool(consulta_procesada, indice_a_usar)
            return [(doc_id, 1.0) for doc_id in docs]
        elif modelo_ir == "vsm":
            return VSM(consulta_procesada, documentos)
        elif modelo_ir == "probabilistico":
            return MPB(consulta_procesada, documentos)
        elif modelo_ir == "bm25":
            return BM25(consulta_procesada, documentos)
        else:
            return []
    except Exception as e:
        print(f"Error ejecutando modelo {modelo_ir}: {e}")
        return []