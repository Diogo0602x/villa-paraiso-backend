"""
Script para migrar dados de vendas das observações para campos estruturados
"""
import sys
import re
from pathlib import Path
from decimal import Decimal

# Adicionar raiz do projeto ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.models.lote import Lote, StatusLote
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def extrair_dados_venda(observacoes: str) -> dict:
    """Extrai dados de venda das observações formatadas"""
    if not observacoes or "VENDIDO" not in observacoes:
        return {}
    
    dados = {}
    
    # Extrair comprador
    match_comprador = re.search(r'Comprador:\s*(.+)', observacoes)
    if match_comprador:
        dados['comprador'] = match_comprador.group(1).strip()
    
    # Extrair valor total
    match_valor = re.search(r'Valor Total:\s*R\$\s*([\d.,]+)', observacoes)
    if match_valor:
        valor_str = match_valor.group(1).replace('.', '').replace(',', '.')
        try:
            dados['valor_total'] = Decimal(valor_str)
        except:
            pass
    
    # Extrair entrada
    match_entrada = re.search(r'Entrada:\s*R\$\s*([\d.,]+)', observacoes)
    if match_entrada:
        entrada_str = match_entrada.group(1).replace('.', '').replace(',', '.')
        try:
            dados['entrada'] = Decimal(entrada_str)
        except:
            pass
    
    # Extrair parcelamento
    match_parcelamento = re.search(r'Parcelamento:\s*(.+?)(?:\n|$)', observacoes, re.MULTILINE)
    if match_parcelamento:
        dados['parcelamento'] = match_parcelamento.group(1).strip()
    
    # Extrair observações específicas da venda
    match_obs = re.search(r'Observações:\s*(.+?)(?:\n|$)', observacoes, re.MULTILINE)
    if match_obs:
        dados['observacoes_venda'] = match_obs.group(1).strip()
    
    return dados


def migrar_vendas(db: Session):
    """Migra dados de vendas das observações para campos estruturados"""
    logger.info("🔄 Migrando dados de vendas para campos estruturados...")
    
    lotes_vendidos = db.query(Lote).filter(Lote.status == StatusLote.VENDIDO).all()
    
    total_migrados = 0
    total_erros = 0
    
    for lote in lotes_vendidos:
        try:
            # Se já tem dados estruturados, pular
            if lote.comprador and lote.valor_total_venda:
                logger.info(f"⏭️  Lote {lote.numero} já tem dados estruturados, pulando...")
                continue
            
            # Extrair dados das observações
            dados = extrair_dados_venda(lote.observacoes or "")
            
            if dados:
                lote.comprador = dados.get('comprador')
                lote.valor_total_venda = dados.get('valor_total')
                lote.entrada_venda = dados.get('entrada')
                lote.parcelamento_venda = dados.get('parcelamento')
                lote.observacoes_venda = dados.get('observacoes_venda')
                
                db.add(lote)
                total_migrados += 1
                logger.info(f"✓ Lote {lote.numero} migrado: {dados.get('comprador')}")
            else:
                logger.warning(f"⚠️  Lote {lote.numero} não tem dados de venda nas observações")
                total_erros += 1
                
        except Exception as e:
            logger.error(f"❌ Erro ao migrar lote {lote.numero}: {e}")
            total_erros += 1
    
    db.commit()
    logger.info(f"✅ Migração concluída: {total_migrados} lotes migrados, {total_erros} erros")


def main():
    """Função principal"""
    logger.info("🚀 Iniciando migração de dados de vendas...")
    
    db = SessionLocal()
    try:
        migrar_vendas(db)
        logger.info("🎉 Migração concluída com sucesso!")
    except Exception as e:
        logger.error(f"❌ Erro na migração: {e}", exc_info=True)
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
