import streamlit as st
import pandas as pd
from agente_gemini import processar_pergunta, limpar_memoria, obter_memoria
import tools
import os
import glob

st.set_page_config(
    page_title="Agente de Análise CSV com IA",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Agente de IA para Análise de Dados CSV")
st.markdown("**Análise Exploratória Automatizada com Inteligência Artificial**")
st.markdown("---")

with st.sidebar:
    st.header("📂 Upload de Dados")
    uploaded_file = st.file_uploader(
        "Carregar arquivo CSV",
        type=['csv'],
        help="Faça upload de qualquer arquivo CSV para análise"
    )
    
    if uploaded_file is not None:
        with open("temp_uploaded.csv", "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        resultado_carga = tools.carregar_csv("temp_uploaded.csv")
        st.success(f"Arquivo carregado: {uploaded_file.name}")
        
        if tools.current_df is not None:
            st.info(f"{tools.current_df.shape[0]} linhas x {tools.current_df.shape[1]} colunas")
            
            with st.expander("Pré-visualização dos dados"):
                st.dataframe(tools.current_df.head(10))
    
    st.markdown("---")
    st.header("Exemplos de Perguntas")
    st.markdown("""
    - Qual o valor máximo da variável V12?
    - Quais os valores mais frequentes?
    - Existem valores nulos?
    - Qual a média de cada variável?
    - Calcule as correlações
    - Crie um histograma da coluna Amount
    - Faça um boxplot da coluna V1
    - Gere um heatmap
    """)
    
    if st.button("Limpar Memória"):
        limpar_memoria()
        st.success("Memória limpa!")

if tools.current_df is None:
    st.info("Por favor, faça upload de um arquivo CSV para começar")
else:
    pergunta = st.text_input(
        "Faça sua pergunta sobre os dados:",
        placeholder="Ex: Qual o valor máximo da variável V12?"
    )
    
    col1, col2 = st.columns([1, 5])
    with col1:
        analisar = st.button("Analisar", type="primary")
    with col2:
        if st.button("Ver Memória"):
            st.info(obter_memoria())
    
    if analisar and pergunta:
        with st.spinner("Processando com Gemini AI..."):
            resposta = processar_pergunta(pergunta)
            st.markdown("### Resposta do Agente")
            st.markdown(resposta)
            
            # Mostrar gráficos gerados
            graficos_gerados = []
            graficos_gerados.extend(glob.glob('histograma_*.png'))
            graficos_gerados.extend(glob.glob('boxplot_*.png'))
            graficos_gerados.extend(glob.glob('heatmap_*.png'))
            graficos_gerados.extend(glob.glob('scatter_*.png'))
            
            graficos_gerados = sorted(graficos_gerados, key=os.path.getmtime, reverse=True)
            
            if graficos_gerados:
                st.markdown("### 📊 Gráficos Gerados")
                cols = st.columns(2)
                for idx, img in enumerate(graficos_gerados[:4]):
                    with cols[idx % 2]:
                        st.image(img, caption=img.replace('.png', '').replace('_', ' ').title(), use_container_width=True)

st.markdown("---")
st.markdown("**Desenvolvido com Gemini 2.0 Flash + Streamlit**")



