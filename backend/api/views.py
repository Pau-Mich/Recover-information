# api/views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .ri_core import ejecutar_modelo  # si usas la función general
from .ri_data import DOCUMENTOS, INDICE_INVERTIDO


@api_view(["POST"])
def search(request):
    consulta = request.data.get("query", "")
    modelo_ir = request.data.get("ir_model", "booleano")      # 'booleano', 'vsm', 'probabilistico', 'bm25'
    usar_stemming = request.data.get("use_stemming", False)
    tipo_stemmer = request.data.get("stemmer", None)
    
    if usar_stemming and not tipo_stemmer:
        return Response({
            "error": "Si usa stemming, debe especificar un tipo de stemmer"
    }, status=400)

    resultados = ejecutar_modelo(
        consulta,
        modelo_ir,
        usar_stemming,
        tipo_stemmer,
        DOCUMENTOS,
        INDICE_INVERTIDO,
    )

    salida = [
        {
            "doc_id": doc_id,
            "score": float(score),
            # "texto": DOCUMENTOS.get(doc_id, ""),
        }
        for doc_id, score in resultados
    ]

    return Response({
        "query": consulta,
        "model": modelo_ir,
        "use_stemming": usar_stemming,
        "stemmer": tipo_stemmer,
        "results": salida,
    })

