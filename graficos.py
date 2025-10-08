import matplotlib.pyplot as plt
import seaborn as sns
import tools
import numpy as np

plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")

def criar_histograma(coluna: str) -> str:
    if tools.current_df is None:
        return "Erro: Nenhum dataset carregado."
    
    if coluna not in tools.current_df.columns:
        return f"Erro: Coluna '{coluna}' não encontrada."
    
    try:
        plt.figure(figsize=(10, 6))
        plt.hist(tools.current_df[coluna].dropna(), bins=50, edgecolor='black', alpha=0.7)
        plt.title(f'Histograma - {coluna}', fontsize=14, fontweight='bold')
        plt.xlabel(coluna, fontsize=12)
        plt.ylabel('Frequência', fontsize=12)
        plt.grid(True, alpha=0.3)
        
        filename = f'histograma_{coluna}.png'
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        
        media = tools.current_df[coluna].mean()
        mediana = tools.current_df[coluna].median()
        desvio = tools.current_df[coluna].std()
        
        return f"📊 HISTOGRAMA CRIADO - {coluna}\n" + "─"*50 + f"\n✅ Arquivo salvo: {filename}\n📈 Estatísticas:\nMédia: {media:.2f}\nMediana: {mediana:.2f}\nDesvio padrão: {desvio:.2f}\nValores analisados: {tools.current_df[coluna].count():,}\n📌 O histograma mostra a distribuição dos valores da variável."
    except Exception as e:
        return f"Erro ao criar histograma: {str(e)}"

def criar_boxplot(coluna: str) -> str:
    if tools.current_df is None:
        return "Erro: Nenhum dataset carregado."
    
    if coluna not in tools.current_df.columns:
        return f"Erro: Coluna '{coluna}' não encontrada."
    
    try:
        plt.figure(figsize=(10, 6))
        plt.boxplot(tools.current_df[coluna].dropna(), vert=True, patch_artist=True)
        plt.title(f'Boxplot - {coluna}', fontsize=14, fontweight='bold')
        plt.ylabel(coluna, fontsize=12)
        plt.grid(True, alpha=0.3)
        
        filename = f'boxplot_{coluna}.png'
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        
        q1 = tools.current_df[coluna].quantile(0.25)
        q3 = tools.current_df[coluna].quantile(0.75)
        iqr = q3 - q1
        outliers_inf = (tools.current_df[coluna] < (q1 - 1.5 * iqr)).sum()
        outliers_sup = (tools.current_df[coluna] > (q3 + 1.5 * iqr)).sum()
        
        return f"📊 BOXPLOT CRIADO - {coluna}\n" + "─"*50 + f"\n✅ Arquivo salvo: {filename}\n📊 Análise de Outliers:\nQ1: {q1:.2f}\nQ3: {q3:.2f}\nIQR: {iqr:.2f}\nOutliers inferiores: {outliers_inf}\nOutliers superiores: {outliers_sup}\n📌 O boxplot ajuda a identificar valores atípicos."
    except Exception as e:
        return f"Erro ao criar boxplot: {str(e)}"

def criar_heatmap_correlacao() -> str:
    if tools.current_df is None:
        return "Erro: Nenhum dataset carregado."
    
    try:
        colunas_numericas = tools.current_df.select_dtypes(include=['int64', 'float64'])
        if colunas_numericas.empty:
            return "Erro: Não há colunas numéricas para calcular correlação."
        
        correlacao = colunas_numericas.corr()
        
        plt.figure(figsize=(12, 10))
        sns.heatmap(correlacao, annot=False, cmap='coolwarm', center=0, linewidths=0.5, cbar_kws={"shrink": 0.8})
        plt.title('Heatmap de Correlação', fontsize=14, fontweight='bold')
        plt.tight_layout()
        
        filename = 'heatmap_correlacao.png'
        plt.savefig(filename, dpi=150, bbox_inches='tight')
        plt.close()
        
        return f"📊 HEATMAP DE CORRELAÇÃO CRIADO\n" + "─"*50 + f"\n✅ Arquivo salvo: {filename}\n📊 Análise:\nVariáveis analisadas: {len(colunas_numericas.columns)}\n📌 Cores quentes (vermelho) = correlação positiva\n📌 Cores frias (azul) = correlação negativa"
    except Exception as e:
        return f"Erro ao criar heatmap: {str(e)}"


