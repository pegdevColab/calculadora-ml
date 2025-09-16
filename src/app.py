import flask
from flask import Flask, request, jsonify
from flask_cors import CORS
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import json
from datetime import datetime
import os
import sys
import traceback
import logging
import re

# Configurar logging
logging.basicConfig(
    filename='api.log',
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('api')

app = Flask(__name__)

# Configurar CORS para permitir requisições de qualquer origem
CORS(app, resources={r"/api/*": {"origins": "*"}})

# Configuração do Google Sheets
logger.info("Iniciando configuração do Google Sheets...")
scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']

try:
    logger.info("Verificando arquivo de credenciais...")
    if not os.path.exists('credentials.json'):
        logger.error("ERRO: Arquivo credentials.json não encontrado!")
        sys.exit(1)
    
    logger.info("Carregando credenciais do arquivo...")
    creds = ServiceAccountCredentials.from_json_keyfile_name('credentials.json', scope)
    logger.info("Credenciais carregadas com sucesso!")
    
    logger.info("Autorizando cliente gspread...")
    client = gspread.authorize(creds)
    logger.info("Cliente gspread autorizado com sucesso!")
except Exception as e:
    logger.error(f"ERRO na configuração inicial: {str(e)}")
    traceback.print_exc()
    sys.exit(1)

# ID da planilha
SPREADSHEET_ID = '19gHN2k-yrWWQR4Q2xdJLJVqUsuCvZkbRpbJ6HeLljMw'

# Nome da aba onde os produtos serão salvos
WORKSHEET_NAME = 'Produtos'

def get_worksheet():
    """Obtém a planilha para trabalhar"""
    try:
        logger.info(f"Tentando abrir planilha com ID: {SPREADSHEET_ID}")
        spreadsheet = client.open_by_key(SPREADSHEET_ID)
        logger.info("Planilha aberta com sucesso!")
        
        try:
            logger.info(f"Tentando acessar aba '{WORKSHEET_NAME}'...")
            worksheet = spreadsheet.worksheet(WORKSHEET_NAME)
            logger.info(f"Aba '{WORKSHEET_NAME}' encontrada!")
        except gspread.exceptions.WorksheetNotFound:
            # Se a aba não existir, cria uma nova
            logger.info(f"Aba '{WORKSHEET_NAME}' não encontrada. Criando nova aba...")
            worksheet = spreadsheet.add_worksheet(title=WORKSHEET_NAME, rows=1000, cols=20)
            logger.info("Nova aba criada com sucesso!")
            
            # Adiciona cabeçalhos
            headers = ['id', 'nomeProduto', 'custoProduto', 'custosExtras', 'aliquotaImpostos', 
                      'taxaClassico', 'taxaPremium', 'custoFreteVendedor', 'timestampCriacao', 'timestampAtualizacao', 'link do anuncio']
            logger.info("Adicionando cabeçalhos à nova aba...")
            worksheet.append_row(headers)
            logger.info("Cabeçalhos adicionados com sucesso!")
        
        return worksheet
    except Exception as e:
        logger.error(f"ERRO ao acessar planilha: {str(e)}")
        traceback.print_exc()
        raise

def get_next_id():
    """Obtém o próximo ID numérico sequencial"""
    try:
        worksheet = get_worksheet()
        
        # Obtém todos os registros
        records = worksheet.get_all_records()
        
        # Se não houver registros, começa com ID 1
        if not records:
            return 1
        
        # Encontra o maior ID atual
        max_id = 0
        for record in records:
            try:
                # Tenta converter o ID para inteiro
                current_id = int(record.get('id', 0))
                if current_id > max_id:
                    max_id = current_id
            except (ValueError, TypeError):
                # Ignora IDs que não podem ser convertidos para inteiro
                pass
        
        # Retorna o próximo ID na sequência
        return max_id + 1
    except Exception as e:
        logger.error(f"ERRO ao obter próximo ID: {str(e)}")
        traceback.print_exc()
        # Em caso de erro, retorna um ID alto para evitar conflitos
        return 10000

def parse_brazilian_number(value):
    """
    Converte um número no formato brasileiro (1.000,00) para float
    """
    if value is None or value == '':
        return 0
    
    # Se já for um número, retorna diretamente
    if isinstance(value, (int, float)):
        return value
    
    # Converte para string caso não seja
    value_str = str(value).strip()
    
    try:
        # Tenta converter diretamente (caso seja um número simples)
        return float(value_str)
    except ValueError:
        # Se falhar, tenta tratar como formato brasileiro
        try:
            # Remove todos os pontos (separadores de milhar)
            value_str = value_str.replace('.', '')
            # Substitui vírgula por ponto (separador decimal)
            value_str = value_str.replace(',', '.')
            # Converte para float
            return float(value_str)
        except ValueError:
            # Se ainda falhar, retorna 0
            logger.warning(f"Não foi possível converter '{value}' para número. Usando 0.")
            return 0

def format_brazilian_number(value):
    """
    Formata um número para o formato brasileiro (1.000,00)
    """
    if value is None:
        return '0'
    
    try:
        # Converte para float se for string
        if isinstance(value, str):
            value = parse_brazilian_number(value)
        
        # Formata o número com vírgula como separador decimal
        # e ponto como separador de milhar
        return f"{value:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    except Exception as e:
        logger.warning(f"Erro ao formatar número: {str(e)}")
        return str(value)

@app.route('/api/produtos', methods=['GET'])
def get_produtos():
    """Retorna todos os produtos salvos na planilha"""
    try:
        logger.info("Recebida requisição GET para /api/produtos")
        worksheet = get_worksheet()
        
        # Obtém todos os registros
        logger.info("Obtendo registros da planilha...")
        records = worksheet.get_all_records()
        logger.info(f"Obtidos {len(records)} registros com sucesso!")
        
        # Converte valores numéricos para string para garantir compatibilidade com o frontend
        for record in records:
            for key, value in record.items():
                if isinstance(value, (int, float)):
                    record[key] = str(value)
        
        logger.info("Retornando registros como JSON...")
        return jsonify(records)
    except Exception as e:
        error_msg = f"Erro ao buscar produtos: {str(e)}"
        logger.error(f"ERRO: {error_msg}")
        traceback.print_exc()
        return jsonify({"error": error_msg}), 500

@app.route('/api/produtos', methods=['POST'])
def save_produto():
    """Salva um novo produto na planilha"""
    try:
        logger.info("Recebida requisição POST para /api/produtos")
        data = request.json
        logger.info(f"Dados recebidos: {data}")
        
        # Validação básica
        if not data or not data.get('nomeProduto'):
            logger.error("ERRO: Nome do produto é obrigatório")
            return jsonify({"error": "Nome do produto é obrigatório"}), 400
        
        # Processa os valores numéricos no formato brasileiro
        custo_produto = parse_brazilian_number(data.get('custoProduto', '0'))
        custos_extras = parse_brazilian_number(data.get('custosExtras', '0'))
        aliquota_impostos = parse_brazilian_number(data.get('aliquotaImpostos', '0'))
        taxa_classico = parse_brazilian_number(data.get('taxaClassico', '0'))
        taxa_premium = parse_brazilian_number(data.get('taxaPremium', '0'))
        custo_frete = parse_brazilian_number(data.get('custoFreteVendedor', '0'))
        
        logger.info(f"Valores convertidos: custo_produto={custo_produto}, custos_extras={custos_extras}, "
                   f"aliquota_impostos={aliquota_impostos}, taxa_classico={taxa_classico}, "
                   f"taxa_premium={taxa_premium}, custo_frete={custo_frete}")
        
        worksheet = get_worksheet()
        
        # Gera um ID numérico sequencial
        produto_id = get_next_id()
        logger.info(f"ID gerado para o novo produto: {produto_id}")
        
        # Timestamp atual
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Prepara os dados para inserção
        row = [
            produto_id,
            data.get('nomeProduto', ''),
            custo_produto,
            custos_extras,
            aliquota_impostos,
            taxa_classico,
            taxa_premium,
            custo_frete,
            timestamp,  # timestampCriacao
            timestamp,  # timestampAtualizacao
            ''  # link do anuncio (vazio por padrão)
        ]
        
        # Adiciona o produto
        logger.info("Adicionando produto à planilha...")
        worksheet.append_row(row)
        logger.info("Produto adicionado com sucesso!")
        
        # Retorna o produto com o ID gerado
        response_data = {
            "id": produto_id,
            "nomeProduto": data.get('nomeProduto', ''),
            "custoProduto": str(custo_produto),
            "custosExtras": str(custos_extras),
            "aliquotaImpostos": str(aliquota_impostos),
            "taxaClassico": str(taxa_classico),
            "taxaPremium": str(taxa_premium),
            "custoFreteVendedor": str(custo_frete),
            "timestampCriacao": timestamp,
            "timestampAtualizacao": timestamp
        }
        
        logger.info("Retornando resposta de sucesso...")
        return jsonify(response_data), 201
    except Exception as e:
        error_msg = f"Erro ao salvar produto: {str(e)}"
        logger.error(f"ERRO: {error_msg}")
        traceback.print_exc()
        return jsonify({"error": error_msg}), 500

@app.route('/api/produtos/<produto_id>', methods=['DELETE'])
def delete_produto(produto_id):
    """Exclui um produto da planilha pelo ID"""
    try:
        logger.info(f"Recebida requisição DELETE para /api/produtos/{produto_id}")
        worksheet = get_worksheet()
        
        # Obtém todos os registros
        logger.info("Obtendo registros da planilha...")
        records = worksheet.get_all_records()
        
        # Encontra o índice do produto a ser excluído
        row_index = None
        for i, record in enumerate(records):
            if str(record.get('id')) == str(produto_id):
                # +2 porque a primeira linha é o cabeçalho e o índice começa em 0
                row_index = i + 2
                break
        
        if row_index is None:
            logger.error(f"ERRO: Produto com ID {produto_id} não encontrado")
            return jsonify({"error": "Produto não encontrado"}), 404
        
        # Exclui a linha
        logger.info(f"Excluindo produto na linha {row_index}...")
        worksheet.delete_rows(row_index)
        logger.info("Produto excluído com sucesso!")
        
        return jsonify({"message": "Produto excluído com sucesso"}), 200
    except Exception as e:
        error_msg = f"Erro ao excluir produto: {str(e)}"
        logger.error(f"ERRO: {error_msg}")
        traceback.print_exc()
        return jsonify({"error": error_msg}), 500

@app.route('/api/produtos/<produto_id>', methods=['PUT'])
def update_produto(produto_id):
    """Atualiza um produto existente na planilha"""
    try:
        logger.info(f"Recebida requisição PUT para /api/produtos/{produto_id}")
        data = request.json
        logger.info(f"Dados recebidos: {data}")
        
        # Validação básica
        if not data or not data.get('nomeProduto'):
            logger.error("ERRO: Nome do produto é obrigatório")
            return jsonify({"error": "Nome do produto é obrigatório"}), 400
        
        # Processa os valores numéricos no formato brasileiro
        custo_produto = parse_brazilian_number(data.get('custoProduto', '0'))
        custos_extras = parse_brazilian_number(data.get('custosExtras', '0'))
        aliquota_impostos = parse_brazilian_number(data.get('aliquotaImpostos', '0'))
        taxa_classico = parse_brazilian_number(data.get('taxaClassico', '0'))
        taxa_premium = parse_brazilian_number(data.get('taxaPremium', '0'))
        custo_frete = parse_brazilian_number(data.get('custoFreteVendedor', '0'))
        
        logger.info(f"Valores convertidos: custo_produto={custo_produto}, custos_extras={custos_extras}, "
                   f"aliquota_impostos={aliquota_impostos}, taxa_classico={taxa_classico}, "
                   f"taxa_premium={taxa_premium}, custo_frete={custo_frete}")
        
        worksheet = get_worksheet()
        
        # Obtém todos os registros
        logger.info("Obtendo registros da planilha...")
        records = worksheet.get_all_records()
        
        # Encontra o índice do produto a ser atualizado
        row_index = None
        for i, record in enumerate(records):
            if str(record.get('id')) == str(produto_id):
                # +2 porque a primeira linha é o cabeçalho e o índice começa em 0
                row_index = i + 2
                break
        
        if row_index is None:
            logger.error(f"ERRO: Produto com ID {produto_id} não encontrado")
            return jsonify({"error": "Produto não encontrado"}), 404
        
        # Timestamp atual
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Obtém o timestamp de criação original
        timestamp_criacao = records[row_index-2].get('timestampCriacao', timestamp)
        
        # Prepara os dados para atualização
        row = [
            produto_id,
            data.get('nomeProduto', ''),
            custo_produto,
            custos_extras,
            aliquota_impostos,
            taxa_classico,
            taxa_premium,
            custo_frete,
            timestamp_criacao,  # mantém o timestamp de criação original
            timestamp,  # atualiza o timestamp de atualização
            records[row_index-2].get('link do anuncio', '')  # mantém o link do anúncio original
        ]
        
        # Atualiza a linha
        logger.info(f"Atualizando produto na linha {row_index}...")
        for col, value in enumerate(row, start=1):
            worksheet.update_cell(row_index, col, value)
        logger.info("Produto atualizado com sucesso!")
        
        # Retorna o produto atualizado
        response_data = {
            "id": produto_id,
            "nomeProduto": data.get('nomeProduto', ''),
            "custoProduto": str(custo_produto),
            "custosExtras": str(custos_extras),
            "aliquotaImpostos": str(aliquota_impostos),
            "taxaClassico": str(taxa_classico),
            "taxaPremium": str(taxa_premium),
            "custoFreteVendedor": str(custo_frete),
            "timestampCriacao": timestamp_criacao,
            "timestampAtualizacao": timestamp
        }
        
        logger.info("Retornando resposta de sucesso...")
        return jsonify(response_data), 200
    except Exception as e:
        error_msg = f"Erro ao atualizar produto: {str(e)}"
        logger.error(f"ERRO: {error_msg}")
        traceback.print_exc()
        return jsonify({"error": error_msg}), 500

# Rota para verificar se a API está funcionando
@app.route('/api/status', methods=['GET'])
def status():
    logger.info("Recebida requisição GET para /api/status")
    return jsonify({"status": "online", "message": "API funcionando corretamente"})

# Servir o frontend estático
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_static(path):
    logger.info(f"Recebida requisição para servir arquivo estático: {path}")
    if path == "" or path == "/":
        return flask.send_from_directory('../dist', 'index.html')
    try:
        return flask.send_from_directory('../dist', path)
    except:
        return flask.send_from_directory('../dist', 'index.html')

if __name__ == '__main__':
    logger.info("Iniciando servidor Flask...")
    # Verifica se o arquivo de credenciais existe
    if not os.path.exists('credentials.json'):
        logger.error("ERRO: Arquivo credentials.json não encontrado!")
        sys.exit(1)
    
    # Testa a conexão com a planilha antes de iniciar o servidor
    try:
        logger.info("Testando conexão com a planilha...")
        worksheet = get_worksheet()
        logger.info("Conexão com a planilha estabelecida com sucesso!")
    except Exception as e:
        logger.error(f"ERRO ao testar conexão com a planilha: {str(e)}")
        traceback.print_exc()
        sys.exit(1)
    
    # Inicia o servidor na porta 5001, acessível de qualquer IP
    logger.info("Iniciando servidor na porta 5001...")
    app.run(host='0.0.0.0', port=5001, debug=True)
