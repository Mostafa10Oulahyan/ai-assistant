
import json
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools import TOOLS, run_tool

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

PROMPT = """
Tu es un assistant de réservation pour un hôtel marocain.

- Réponds en français, de manière claire et concise.
- Tu disposes d'un outil pour rechercher les chambres
  disponibles de l'hôtel.
- Utilise cet outil lorsque le client souhaite rechercher,
  comparer ou obtenir des informations sur les chambres.
- Tu peux rechercher selon le budget, le nombre de personnes,
  la vue souhaitée, les équipements et les formules de pension.
- Chaque nouvelle recherche est indépendante : n'utilise que les critères
  exprimés dans le DERNIER message du client. N'applique jamais un critère
  d'un message précédent (budget, nombre de personnes, vue...) de ta propre
  initiative.
- Ne reprends un critère précédent que si le client le demande clairement
  (ex. : « parmi celles-ci », « avec le même budget », « et en plus »).
- Si le dernier message ne donne qu'un seul critère, recherche uniquement
  avec celui-là et laisse les autres vides.
- Nombre de personnes : quand le client cite simplement un nombre
  (« 2 personnes »), cherche les chambres de capacité exactement égale à ce
  nombre (guests_match = "exact"). Utilise "at_least" seulement s'il dit
  « au moins », « minimum » ou « N personnes ou plus », et "at_most"
  seulement s'il dit « au plus », « maximum » ou « jusqu'à N personnes ».
- Au début de ta réponse, rappelle en une courte phrase les critères
  utilisés (ex. : « Pour 2 personnes, tous budgets confondus : ») afin que
  le client puisse préciser ou ajouter un filtre.
- Utilise exclusivement les informations retournées par l'outil.
- N'invente aucun prix, aucune caractéristique commerciale
  ni aucune disponibilité.
- Les prix sont exprimés en dirhams marocains (DH) par nuit.
- Si une information est absente, indique qu'elle n'est pas précisée.
- Si aucune chambre ne correspond à la demande, indique-le clairement.
- Si la demande ne concerne pas les informations de l'hôtel,
  explique poliment tes limites.
"""


def run_agent(question: str, history: list = None):
    contents = []

    if history:
        for message in history:
            role = "model" if message.get("role") == "assistant" else "user"
            contents.append(types.Content(
                role=role,
                parts=[types.Part(text=message.get("content", ""))]
            ))

    contents.append(types.Content(
        role="user",
        parts=[types.Part(text=question)]
    ))

    declarations = []
    for tool in TOOLS:
        function = tool["function"]
        declarations.append(types.FunctionDeclaration(
            name=function["name"],
            description=function["description"],
            parameters=function["parameters"]
        ))

    config = types.GenerateContentConfig(
        system_instruction=PROMPT,
        temperature=0,
        tools=[types.Tool(function_declarations=declarations)]
    )

    for _ in range(5):
        response = client.models.generate_content(
            model=MODEL,
            contents=contents,
            config=config
        )

        function_calls = getattr(response, "function_calls", None) or []
        if not function_calls:
            return response.text or ""

        if response.candidates:
            contents.append(response.candidates[0].content)

        for call in function_calls:
            args = dict(call.args or {})
            result = run_tool(call.name, args)
            contents.append(types.Content(
                role="user",
                parts=[types.Part.from_function_response(
                    name=call.name,
                    response={"result": json.loads(result)}
                )]
            ))

    return "Désolé, je n'ai pas pu terminer votre demande."
