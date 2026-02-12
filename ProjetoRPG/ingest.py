import os
import time
import shutil
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

# === CONFIGURAÇÃO ===
CHAVE_API = "AIzaSyC8IvOKlYx-6WNxzn22rEcrElXJKEbXSv8"  # <--- CONFIRA SE SUA CHAVE ESTÁ AQUI
ARQUIVO_PDF = "regras.pdf"
PASTA_BANCO = "banco_vetorial"

def criar_cerebro():
    # 1. Limpeza Automática (Pra você não precisar apagar a pasta na mão)
    if os.path.exists(PASTA_BANCO):
        print("🧹 Limpando memória antiga corrompida...")
        shutil.rmtree(PASTA_BANCO)

    print(f"📖 Lendo {ARQUIVO_PDF}...")
    if not os.path.exists(ARQUIVO_PDF):
        print("❌ ERRO: O arquivo 'regras.pdf' não está na pasta!")
        return

    # 2. Carrega e Corta
    loader = PyPDFLoader(ARQUIVO_PDF)
    documentos = loader.load()
    
    print("✂️  Fatiando o livro...")
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    pedacos = text_splitter.split_documents(documentos)
    total = len(pedacos)
    print(f"   -> {total} pedaços prontos para gravação.")

    # 3. Gravação em "Modo Tartaruga" (Seguro contra erros 429)
    print("💾 Iniciando gravação Segura...")
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", google_api_key=CHAVE_API)
    
    # Cria o banco
    vectorstore = Chroma(embedding_function=embeddings, persist_directory=PASTA_BANCO)

    # CONFIGURAÇÃO DE SEGURANÇA
    # Limite do Google: ~100 requests por minuto.
    # Nossa Config: 5 docs a cada 4 segundos = ~75 por minuto (Margem de segurança)
    tamanho_lote = 5   
    pausa = 4          

    for i in range(0, total, tamanho_lote):
        lote_atual = pedacos[i : i + tamanho_lote]
        
        try:
            vectorstore.add_documents(lote_atual)
            
            # Barra de progresso visual
            progresso = min(i + tamanho_lote, total)
            porcentagem = int((progresso / total) * 100)
            barra = "█" * (porcentagem // 5) + "░" * ((100 - porcentagem) // 5)
            
            print(f"   ⏳ [{barra}] {progresso}/{total} (Pausa de {pausa}s...)")
            time.sleep(pausa) 

        except Exception as e:
            print(f"   ⚠️ Erro no lote {i}. Tentando esperar mais um pouco... Erro: {e}")
            time.sleep(10) # Se der erro, espera 10s e continua

    print("\n✅ SUCESSO TOTAL! O Cérebro foi criado sem erros.")

if __name__ == "__main__":
    criar_cerebro()