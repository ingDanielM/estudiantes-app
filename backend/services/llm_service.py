import os
import json
import requests
from fastapi import HTTPException

# Puedes cambiar el modelo al que prefieras
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_NAME = "google/gemini-2.5-flash"  # Modelo rápido, económico y excelente para estructurar JSON

def generate_recipe_from_llm(ingredients_list: list[str]) -> dict:
    """
    Toma una lista de nombres de ingredientes, construye el prompt,
    envía la solicitud a OpenRouter y retorna el JSON parseado.
    """
    if not OPENROUTER_API_KEY or OPENROUTER_API_KEY == "TU_API_KEY_DE_OPENROUTER_AQUI":
        raise HTTPException(
            status_code=500, 
            detail="Falta la API Key de OpenRouter en el servicio de IA."
        )

    if not ingredients_list:
        raise HTTPException(
            status_code=400, 
            detail="No tienes ingredientes suficientes en tu inventario para generar una receta."
        )

    # Convertir la lista a texto legible para el prompt
    ingredients_string = ", ".join(ingredients_list)

    # Ingeniería de Prompts estricta para garantizar el JSON exacto del profesor
    system_prompt = (
        "Eres un chef profesional experto y un asistente de Inteligencia Artificial.\n"
        "Tu tarea es generar una receta de cocina utilizando de forma prioritaria los ingredientes proporcionados por el usuario.\n"
        "DEBES responder UNICAMENTE con un objeto JSON válido. No incluyas explicaciones, no incluyas introducción, "
        "ni uses bloques de código con formato markdown (como ```json ). Solo devuelve el texto plano del JSON.\n\n"
        "El JSON debe tener exactamente la siguiente estructura de campos:\n"
        "{\n"
        '  "nombre_plato": "Nombre creativo del plato",\n'
        '  "ingredientes": ["ingrediente 1 con su porción sugerida", "ingrediente 2 con su porción sugerida"],\n'
        '  "pasos": ["Paso 1...", "Paso 2..."],\n'
        '  "tiempo_estimado": "Ej: 30 minutos",\n'
        '  "nivel_dificultad": "Ej: Fácil, Intermedio o Difícil"\n'
        "}"
    )

    user_prompt = f"Mis ingredientes actuales en el inventario son: {ingredients_string}. Genera una receta con ellos."

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://localhost:8000",  # Requerido por OpenRouter
        "X-Title": "Estudiantes Recipe App"
    }

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.7
    }

    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=15)
        
        if response.status_code != 200:
            raise HTTPException(
                status_code=502, 
                detail=f"Error externo de OpenRouter: {response.text}"
            )
            
        result_data = response.json()
        raw_content = result_data["choices"][0]["message"]["content"].strip()
        
        # Limpieza de seguridad por si el modelo desobedece y mete marcas de bloque markdown
        if raw_content.startswith("```"):
            raw_content = raw_content.split("\n", 1)[1]
        if raw_content.endswith("```"):
            raw_content = raw_content.rsplit("\n", 1)[0]
        raw_content = raw_content.strip()

        # Parsear el JSON crudo enviado por la IA a un diccionario de Python
        recipe_json = json.loads(raw_content)
        
        # Validación de campos obligatorios requeridos por el profesor
        required_fields = ["nombre_plato", "ingredientes", "pasos", "tiempo_estimado", "nivel_dificultad"]
        for field in required_fields:
            if field not in recipe_json:
                raise ValueError(f"El JSON generado por la IA no contiene el campo obligatorio: '{field}'")
                
        return recipe_json

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=502, 
            detail="La IA no devolvió un formato JSON válido estructurado. Inténtalo de nuevo."
        )
    except ValueError as val_err:
        raise HTTPException(
            status_code=502, 
            detail=f"Estructura inválida de la IA: {str(val_err)}"
        )
    except requests.exceptions.RequestException as req_err:
        raise HTTPException(
            status_code=503, 
            detail=f"No se pudo conectar con el servidor de OpenRouter: {str(req_err)}"
        )