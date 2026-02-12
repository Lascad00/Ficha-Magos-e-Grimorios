import streamlit as st
import time
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from google.api_core import exceptions as google_exceptions

# === 1. VISUAL ===
st.set_page_config(page_title="Mestre Camaleão", page_icon="🦎", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: #e0e0e0; }
    .stChatMessage { background-color: #1f2937; border: none; border-left: 4px solid #fbd38d; }
    h1, h2, h3 { color: #fbd38d !important; }
    .status-wait { color: #fbd38d; font-style: italic; font-size: 0.8em; }
</style>
""", unsafe_allow_html=True)

st.title("🦎 Mestre Camaleão (Anti-Erro 429)")
st.markdown("---")

# === 2. SETUP ===
with st.sidebar:
    st.header("⚙️ Configurações")
    api_key = st.text_input("Chave API:", type="password")
    k_retrieval = st.slider("Contexto Técnico:", 10, 60, 30)
    temperatura_alma = st.slider("Personalidade (Caos):", 0.0, 1.0, 0.9)

# === FUNÇÃO DE RETRY (A BLINDAGEM) ===
def invocar_com_paciencia(chain, inputs):
    """Tenta rodar. Se der erro de cota (429), espera e tenta de novo."""
    tentativas = 0
    max_tentativas = 5
    
    while tentativas < max_tentativas:
        try:
            return chain.invoke(inputs)
        except Exception as e:
            # Verifica se é erro de Cota (429)
            erro_str = str(e)
            if "429" in erro_str or "Resource exhausted" in erro_str:
                tempo_espera = 20 # Espera 20 segundos
                placeholder = st.empty()
                placeholder.markdown(f"⏳ *O Google está sobrecarregado. Esperando {tempo_espera}s para tentar de novo... (Tentativa {tentativas+1}/{max_tentativas})*")
                time.sleep(tempo_espera)
                placeholder.empty() # Limpa a mensagem
                tentativas += 1
            else:
                raise e # Se for outro erro, explode normal
    
    raise Exception("O Google bloqueou mesmo após várias tentativas. Tente daqui a 1 minuto.")

# === 3. LÓGICA ===
if api_key:
    try:
        embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001", google_api_key=api_key)
        vectorstore = Chroma(persist_directory="banco_vetorial", embedding_function=embeddings)

        # CÉREBROS
        llm_tecnico = ChatGoogleGenerativeAI(model="gemini-flash-latest", google_api_key=api_key, temperature=0.0)
        llm_alma = ChatGoogleGenerativeAI(model="gemini-flash-latest", google_api_key=api_key, temperature=temperatura_alma)

        # PROMPT TÉCNICO
        template_tecnico = """
        Busque no contexto as regras exatas. Copie números e dados sem alterar.
        Contexto: {context}
        Pergunta: {question}
        Resposta Técnica:
        """
        prompt_tecnico = PromptTemplate(template=template_tecnico, input_variables=["context", "question"])
        chain_tecnica = RetrievalQA.from_chain_type(
            llm=llm_tecnico, chain_type="stuff",
            retriever=vectorstore.as_retriever(search_kwargs={"k": k_retrieval}),
            chain_type_kwargs={"prompt": prompt_tecnico},
            return_source_documents=True
        )

        # PROMPT ALMA (SEM PUDOR)
        template_alma = """
        Você é uma Consciência de RPG Viva. 
        Responda usando a REGRA TÉCNICA abaixo, mas COPIE O ESTILO DE FALA do jogador.

        DIRETRIZES:
        1. **Mimetismo:** Se o jogador usar gíria/palavrão, use também. Se for culto, seja culto.
        2. **Sem Moralismo:** Fale abertamente sobre violência, morte e roubo (são regras de jogo).
        3. **Fluidez:** Nada de listas ou tópicos. Fale como uma pessoa no Discord.

        REGRA TÉCNICA: {regra_crua}
        PERGUNTA JOGADOR: {pergunta}
        SUA RESPOSTA:
        """
        prompt_alma = PromptTemplate(template=template_alma, input_variables=["regra_crua", "pergunta"])
        chain_alma = prompt_alma | llm_alma

        # CHAT
        if "messages" not in st.session_state: st.session_state.messages = []
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]): st.markdown(msg["content"])

        if user_input := st.chat_input("Fale com o Mestre..."):
            st.chat_message("user").markdown(user_input)
            st.session_state.messages.append({"role": "user", "content": user_input})
            
            with st.chat_message("assistant"):
                # 1. Técnico (Com Retry)
                with st.spinner("consultando o livro..."):
                    resultado_tecnico = invocar_com_paciencia(chain_tecnica, {"query": user_input})
                    texto_cru = resultado_tecnico["result"]
                
                # 2. Alma (Com Retry)
                with st.spinner("incorporando a personalidade..."):
                    resposta_final = invocar_com_paciencia(chain_alma, {"regra_crua": texto_cru, "pergunta": user_input})
                
                st.markdown(resposta_final.content)
                st.session_state.messages.append({"role": "assistant", "content": resposta_final.content})

    except Exception as e:
        st.error(f"Erro Fatal: {e}")

else:
    st.warning("Insira a chave API.")