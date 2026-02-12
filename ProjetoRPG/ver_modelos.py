from google import genai

client = genai.Client(api_key="AIzaSyC8IvOKlYx-6WNxzn22rEcrElXJKEbXSv8")

print("🔍 Buscando modelos disponíveis...")

try:
    # Correção: O comando é apenas .list()
    for model in client.models.list():
        # Vamos imprimir tudo para garantir
        print(f"- {model.name}")
            
except Exception as e:
    print(f"❌ Erro ao listar: {e}")