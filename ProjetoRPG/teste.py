
from google import genai
import time

# Configure sua chave
client = genai.Client(api_key="AIzaSyC8IvOKlYx-6WNxzn22rEcrElXJKEbXSv8")

print("🎲 Tentando conectar com Gemini 2.0 Flash Lite...")

# Lista de tentativas baseada no que apareceu no seu terminal
modelos_para_testar = ["gemini-2.0-flash-lite-001", "gemini-flash-latest"]

for nome_modelo in modelos_para_testar:
    try:
        print(f"Testing: {nome_modelo}...")
        response = client.models.generate_content(
            model=nome_modelo, 
            contents="Diga apenas: 'Conexão estabelecida com sucesso!'"
        )
        
        print("\n" + "="*40)
        print(f"🎉 SUCESSO com o modelo: {nome_modelo}")
        print(f"Resposta da IA: {response.text}")
        print("="*40 + "\n")
        break # Se funcionou, para de tentar

    except Exception as e:
        print(f"❌ Falhou com {nome_modelo}. Erro: {e}")
        time.sleep(1) # Espera um segundinho antes de tentar o próximo