"""
Módulo de inferência para Visão Computacional (Fase 6).
Simula a classificação de imagens de plantas.
"""
from pathlib import Path
import random
import time

def classificar_imagem(imagem: Path) -> str:
    """
    Classifica a imagem e retorna uma descrição do problema identificado.
    
    Args:
        imagem: caminho para o arquivo de imagem.
        
    Returns:
        Texto descritivo da classe detectada e confiança.
    """
    # Simulação de processamento
    time.sleep(1)
    
    # Lista de possíveis diagnósticos para a demo
    diagnosticos = [
        "Saudável (Confiança: 98%)",
        "Ferrugem Asiática (Confiança: 87%) - Recomenda-se fungicida.",
        "Lagarta da Soja (Confiança: 92%) - Monitorar nível de desfolha.",
        "Deficiência de Potássio (Confiança: 75%) - Verificar solo.",
        "Mancha Alvo (Confiança: 82%)"
    ]
    
    # Se o nome do arquivo contiver dicas, usa elas (para demo controlada)
    nome = imagem.name.lower()
    if "saudavel" in nome or "healthy" in nome:
        return diagnosticos[0]
    elif "ferrugem" in nome or "rust" in nome:
        return diagnosticos[1]
    elif "lagarta" in nome or "caterpillar" in nome:
        return diagnosticos[2]
        
    # Caso contrário, aleatório
    return random.choice(diagnosticos)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Uso: python inferencia.py <caminho_da_imagem>")
        sys.exit(1)
    resultado = classificar_imagem(Path(sys.argv[1]))
    print(resultado)