# -*- coding: utf-8 -*-
import google.generativeai as genai
import tools
import graficos
from dotenv import load_dotenv
import os
import re

load_dotenv()
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel('gemini-2.0-flash')

memoria_analises = []
total_tokens_usados = 0

def adicionar_memoria(analise: str):
    memoria_analises.append(analise)

def obter_memoria() -> str:
    if not memoria_analises:
        return "Nenhuma análise foi realizada ainda."
    return "\n".join([f"- {item}" for item in memoria_analises[-10:]])

def limpar_memoria():
    memoria_analises.clear()
    global total_tokens_usados
    total_tokens_usados = 0

def gerar_conclusoes() -> str:
    if not memoria_analises or tools.current_df is None:
        return "❌ Nenhuma análise foi realizada ainda. Faça algumas perguntas primeiro!"
    
    df = tools.current_df
    
    prompt_conclusao = f"""
Você é um cientista de dados. Com base nas análises realizadas, gere CONCLUSÕES COMPLETAS em português do Brasil.

Dataset: {tools.current_filename}
Registros: {df.shape[0]:,} | Variáveis: {df.shape[1]}
Nulos totais: {int(df.isnull().sum().sum())}
Análises realizadas: {len(memoria_analises)}

HISTÓRICO:
{obter_memoria()}

GERE CONCLUSÕES SOBRE:
1. Qualidade e completude dos dados
2. Principais padrões identificados
3. Características relevantes do dataset
4. Outliers e anomalias encontradas
5. Correlações importantes
6. Insights e recomendações

Máximo 400 palavras. Seja específico e técnico.
"""
    
    try:
        response = model.generate_content(prompt_conclusao)
        return "## 📊 CONCLUSÕES DAS ANÁLISES REALIZADAS\n\n" + response.text
    except Exception as e:
        return f"❌ Erro: {str(e)}"

def detectar_colunas_mencionadas(texto: str, df) -> list:
    """Detecta todas as colunas mencionadas no texto."""
    colunas_encontradas = []
    texto_lower = texto.lower()
    
    for col in df.columns:
        if col.lower() in texto_lower or f"'{col}'" in texto or f'"{col}"' in texto:
            colunas_encontradas.append(col)
    
    return colunas_encontradas

def criar_graficos_automaticos(pergunta: str, resposta: str, df):
    """Cria gráficos automaticamente baseado na pergunta E na resposta."""
    graficos_criados = []
    
    pergunta_lower = pergunta.lower()
    resposta_lower = resposta.lower()
    texto_completo = pergunta_lower + " " + resposta_lower
    
    # Detectar colunas mencionadas
    colunas_mencionadas = detectar_colunas_mencionadas(texto_completo, df)
    
    # Palavras-chave que indicam necessidade de gráficos
    precisa_histograma = any(palavra in texto_completo for palavra in [
        'distribuição', 'distribuicao', 'histograma', 'frequência', 'frequencia',
        'valores de', 'faixa de valores', 'range'
    ])
    
    precisa_boxplot = any(palavra in texto_completo for palavra in [
        'outlier', 'valores atípicos', 'valores atipicos', 'boxplot', 'anomalia',
        'valor extremo', 'valores extremos'
    ])
    
    precisa_heatmap = any(palavra in texto_completo for palavra in [
        'correlação', 'correlacao', 'relação entre', 'relacao entre',
        'heatmap', 'mapa de calor', 'matriz de correlação', 'matriz de correlacao'
    ])
    
    # Detectar pedidos explícitos de múltiplos gráficos
    pede_multiplos = any(palavra in pergunta_lower for palavra in [
        'gráficos de', 'graficos de', 'crie os gráficos', 'crie os graficos',
        'gere os gráficos', 'gere os graficos', 'mostre os gráficos', 'mostre os graficos',
        'de 1 a', 'gráficos sugeridos', 'graficos sugeridos', 'gráficos mencionados'
    ])
    
    if pede_multiplos:
        # Criar múltiplos gráficos baseado nas colunas mencionadas
        colunas_numericas = list(df.select_dtypes(include=['int64', 'float64']).columns)
        
        # Se mencionou colunas específicas, usa elas
        if colunas_mencionadas:
            for col in colunas_mencionadas[:5]:
                if col in colunas_numericas:
                    try:
                        graficos_criados.append(graficos.criar_histograma(col))
                    except:
                        pass
                    try:
                        graficos_criados.append(graficos.criar_boxplot(col))
                    except:
                        pass
        else:
            # Senão, cria de várias colunas importantes
            for col in ['Amount', 'Time', 'V1', 'V2', 'V3'][:3]:
                if col in colunas_numericas:
                    try:
                        graficos_criados.append(graficos.criar_histograma(col))
                    except:
                        pass
        
        # Sempre cria heatmap quando pede múltiplos
        try:
            graficos_criados.append(graficos.criar_heatmap_correlacao())
        except:
            pass
        
        return graficos_criados
    
    # Criar gráficos individuais baseado em colunas mencionadas
    if precisa_histograma and colunas_mencionadas:
        for col in colunas_mencionadas[:3]:  # Limita a 3 histogramas
            if col in df.select_dtypes(include=['int64', 'float64']).columns:
                try:
                    graficos_criados.append(graficos.criar_histograma(col))
                except:
                    pass
    
    if precisa_boxplot and colunas_mencionadas:
        for col in colunas_mencionadas[:2]:  # Limita a 2 boxplots
            if col in df.select_dtypes(include=['int64', 'float64']).columns:
                try:
                    graficos_criados.append(graficos.criar_boxplot(col))
                except:
                    pass
    
    if precisa_heatmap:
        try:
            graficos_criados.append(graficos.criar_heatmap_correlacao())
        except:
            pass
    
    return graficos_criados

def processar_pergunta(pergunta: str) -> str:
    if tools.current_df is None:
        return "❌ ERRO: Faça upload de um arquivo CSV pela barra lateral."
    
    # Detectar conclusões
    if any(palavra in pergunta.lower() for palavra in [
        'conclus', 'resumo', 'insights', 'síntese', 'sintese', 'análise geral', 'o que descobriu'
    ]):
        return gerar_conclusoes()
    
    df = tools.current_df
    colunas_numericas = list(df.select_dtypes(include=['int64', 'float64']).columns)
    colunas_categoricas = list(df.select_dtypes(include=['object', 'category']).columns)
    
    # ESTATÍSTICAS COMPLETAS
    stats_completas = {}
    for col in colunas_numericas:
        stats_completas[col] = {
            'tipo': 'numérico',
            'min': float(df[col].min()),
            'max': float(df[col].max()),
            'media': float(df[col].mean()),
            'mediana': float(df[col].median()),
            'desvio_padrao': float(df[col].std()),
            'variancia': float(df[col].var()),
            'q1': float(df[col].quantile(0.25)),
            'q3': float(df[col].quantile(0.75)),
            'valores_unicos': int(df[col].nunique()),
            'valores_nulos': int(df[col].isnull().sum())
        }
    
    # Categorias
    categorias_info = {}
    for col in colunas_categoricas[:5]:
        top_valores = df[col].value_counts().head(5)
        categorias_info[col] = {
            'tipo': 'categórico',
            'valores_unicos': int(df[col].nunique()),
            'mais_frequentes': [{'valor': str(idx), 'freq': int(val)} for idx, val in top_valores.items()],
            'valores_nulos': int(df[col].isnull().sum())
        }
    
    # Correlações
    correlacao_info = ""
    if len(colunas_numericas) > 1:
        corr_matrix = df[colunas_numericas].corr()
        corr_pairs = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                corr_pairs.append({
                    'var1': corr_matrix.columns[i],
                    'var2': corr_matrix.columns[j],
                    'correlacao': float(corr_matrix.iloc[i, j])
                })
        corr_pairs.sort(key=lambda x: abs(x['correlacao']), reverse=True)
        correlacao_info = str(corr_pairs[:10])
    
    # Outliers
    outliers_info = {}
    for col in colunas_numericas[:10]:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        outliers_inf = int((df[col] < (q1 - 1.5 * iqr)).sum())
        outliers_sup = int((df[col] > (q3 + 1.5 * iqr)).sum())
        outliers_info[col] = {
            'outliers_inferiores': outliers_inf,
            'outliers_superiores': outliers_sup,
            'total_outliers': outliers_inf + outliers_sup
        }
    
    # Valores frequentes
    valores_freq = {}
    for col in df.columns[:10]:
        counts = df[col].value_counts()
        if len(counts) > 0:
            valores_freq[col] = {
                'mais_frequente': {'valor': str(counts.index[0]), 'freq': int(counts.iloc[0])},
                'menos_frequente': {'valor': str(counts.index[-1]), 'freq': int(counts.iloc[-1])} if len(counts) > 1 else None
            }
    
    # Temporal
    temporal_info = ""
    if 'Time' in df.columns:
        temporal_info = f"Coluna Time encontrada. Range: {df['Time'].min():.0f} a {df['Time'].max():.0f}. Pode indicar padrão temporal."
    
    prompt = f"""
Você é um especialista em Análise Exploratória de Dados. Responda de forma TÉCNICA, COMPLETA e PRECISA em português do Brasil.

═══════════════════════════════════════════
DATASET: {tools.current_filename}
Dimensões: {df.shape[0]:,} linhas × {df.shape[1]} colunas
═══════════════════════════════════════════

📊 TIPOS DE DADOS:
Numéricas: {len(colunas_numericas)} colunas - {colunas_numericas}
Categóricas: {len(colunas_categoricas)} colunas - {colunas_categoricas}

📈 ESTATÍSTICAS COMPLETAS (min, max, média, mediana, desvio padrão, variância, quartis):
{stats_completas}

📁 VARIÁVEIS CATEGÓRICAS:
{categorias_info}

🔍 DETECÇÃO DE OUTLIERS (método IQR):
{outliers_info}

🔗 TOP 10 CORRELAÇÕES ENTRE VARIÁVEIS:
{correlacao_info}

📊 VALORES MAIS E MENOS FREQUENTES:
{valores_freq}

⏱️ INFORMAÇÃO TEMPORAL:
{temporal_info if temporal_info else 'Nenhuma coluna temporal identificada'}

❓ PERGUNTA DO USUÁRIO:
"{pergunta}"

═══════════════════════════════════════════
INSTRUÇÕES:
═══════════════════════════════════════════

Responda DIRETAMENTE baseado nos dados acima:

✓ Se perguntar sobre TIPOS DE DADOS → Liste numéricas e categóricas
✓ Se perguntar sobre DISTRIBUIÇÃO → Descreva min, max, média, mediana
✓ Se perguntar sobre INTERVALO → Informe mínimo e máximo
✓ Se perguntar sobre TENDÊNCIA CENTRAL → Informe média e mediana
✓ Se perguntar sobre VARIABILIDADE → Informe desvio padrão e variância
✓ Se perguntar sobre PADRÕES TEMPORAIS → Analise coluna Time
✓ Se perguntar sobre VALORES FREQUENTES → Use dados de frequência
✓ Se perguntar sobre OUTLIERS → Use dados calculados
✓ Se perguntar sobre CORRELAÇÃO → Use matriz de correlação
✓ Se perguntar sobre RELAÇÕES → Use correlações

IMPORTANTE: Se mencionar que um gráfico seria útil, diga "O gráfico está sendo gerado automaticamente".

Formato:
- Resposta direta e técnica
- Use números exatos
- Máximo 400 palavras
"""
    
    try:
        response = model.generate_content(prompt)
        resposta = response.text
        
        global total_tokens_usados
        try:
            tokens = model.count_tokens(prompt).total_tokens + model.count_tokens(resposta).total_tokens
            total_tokens_usados += tokens
        except:
            pass
        
        adicionar_memoria(f"{pergunta[:60]}...")
        
        # Criar gráficos automaticamente baseado na pergunta E resposta
        graficos_criados = criar_graficos_automaticos(pergunta, resposta, df)
        
        if graficos_criados:
            resposta += "\n\n" + "\n\n".join(graficos_criados)
        
        return resposta
        
    except Exception as e:
        return f"❌ ERRO: {str(e)}"




