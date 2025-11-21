# api/ri_data.py
import os
from django.conf import settings
from .ri_core import tokenizar  # usaremos la tokenización de tu módulo

# Carpeta donde están los .txt
CORPUS_DIR = os.path.join(settings.BASE_DIR, "api", "corpus")


def cargar_documentos():
    """
    Lee todos los .txt de CORPUS_DIR y devuelve:
    {
      1: "texto del doc1...",
      2: "texto del doc2...",
      ...
    }
    """
    documentos = {}
    # sorted() para que siempre tengan el mismo orden
    for idx, filename in enumerate(sorted(os.listdir(CORPUS_DIR)), start=1):
        if not filename.lower().endswith(".txt"):
            continue
        ruta = os.path.join(CORPUS_DIR, filename)
        with open(ruta, "r", encoding="utf-8") as f:
            documentos[idx] = f.read()
    return documentos


def construir_indice_invertido(documentos):
    """
    Construye:
    {
      "palabra": {id_doc1, id_doc2, ...},
      ...
    }
    """
    indice = {}
    for doc_id, texto in documentos.items():
        tokens = tokenizar(texto)  # de ri_core
        for token in tokens:
            if token not in indice:
                indice[token] = set()
            indice[token].add(doc_id)
    return indice


# Se ejecutan una sola vez al importar el módulo
DOCUMENTOS = cargar_documentos()
INDICE_INVERTIDO = construir_indice_invertido(DOCUMENTOS)
