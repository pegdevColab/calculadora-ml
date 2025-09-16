# Instruções para Deploy Permanente da Calculadora de Precificação do Mercado Livre

## Visão Geral

Este documento contém instruções detalhadas para fazer o deploy permanente da Calculadora de Precificação do Mercado Livre em diferentes plataformas de hospedagem.

## Arquivos Necessários

O pacote `deploy_permanente.zip` contém todos os arquivos necessários:

- `src/app.py` - Aplicação Flask principal
- `src/credentials.json` - Credenciais do Google Sheets
- `src/static/` - Arquivos do frontend (HTML, CSS, JS)
- `requirements.txt` - Dependências Python
- `Procfile` - Configuração para deploy
- `runtime.txt` - Versão do Python

## Opção 1: Deploy no Render.com (Recomendado)

### Passo a passo:

1. **Criar conta no Render.com**
   - Acesse https://render.com
   - Crie uma conta gratuita

2. **Criar novo Web Service**
   - No dashboard, clique em "New" → "Web Service"
   - Escolha "Upload files"

3. **Fazer upload dos arquivos**
   - Faça upload de todos os arquivos do pacote `deploy_permanente`
   - Certifique-se de manter a estrutura de pastas

4. **Configurar o serviço**
   - Nome: `calculadora-ml` (ou outro de sua preferência)
   - Runtime: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `cd src && gunicorn app:app --host 0.0.0.0 --port $PORT`
   - Plano: Free (ou outro de sua escolha)

5. **Deploy**
   - Clique em "Create Web Service"
   - Aguarde o deploy ser concluído
   - Você receberá uma URL permanente

### Configurações importantes:
- Certifique-se de que o arquivo `credentials.json` está na pasta `src/`
- A planilha do Google Sheets deve estar compartilhada com o email: `sitedeprecosml@site-de-precos-ml.iam.gserviceaccount.com`

## Opção 2: Deploy no PythonAnywhere

### Passo a passo:

1. **Criar conta no PythonAnywhere**
   - Acesse https://www.pythonanywhere.com
   - Crie uma conta gratuita

2. **Upload dos arquivos**
   - No dashboard, vá para "Files"
   - Faça upload dos arquivos do projeto
   - Mantenha a estrutura de pastas

3. **Configurar Web App**
   - Vá para "Web" no dashboard
   - Clique em "Add a new web app"
   - Escolha "Flask"
   - Configure o caminho para `src/app.py`

4. **Instalar dependências**
   - Abra um console Bash
   - Execute: `pip3.11 install --user -r requirements.txt`

5. **Configurar WSGI**
   - Edite o arquivo WSGI para apontar para sua aplicação
   - Reinicie a aplicação

## Opção 3: Deploy no Railway.app

### Passo a passo:

1. **Criar conta no Railway**
   - Acesse https://railway.app
   - Crie uma conta

2. **Criar novo projeto**
   - Clique em "New Project"
   - Escolha "Deploy from GitHub repo" ou "Empty Project"

3. **Upload dos arquivos**
   - Se escolheu "Empty Project", faça upload dos arquivos
   - Certifique-se de incluir todos os arquivos necessários

4. **Configurar variáveis de ambiente**
   - Se necessário, configure variáveis de ambiente
   - O Railway detectará automaticamente que é uma aplicação Flask

5. **Deploy**
   - O Railway fará o deploy automaticamente
   - Você receberá uma URL permanente

## Opção 4: Deploy em Servidor Próprio

### Requisitos:
- Servidor Linux (Ubuntu/Debian recomendado)
- Python 3.11
- Nginx (opcional, mas recomendado)

### Passo a passo:

1. **Preparar o servidor**
   ```bash
   sudo apt update
   sudo apt install python3.11 python3.11-venv nginx
   ```

2. **Upload dos arquivos**
   - Faça upload dos arquivos para `/var/www/calculadora-ml/`

3. **Criar ambiente virtual**
   ```bash
   cd /var/www/calculadora-ml/
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

4. **Configurar Gunicorn**
   ```bash
   gunicorn --bind 0.0.0.0:8000 src.app:app
   ```

5. **Configurar Nginx (opcional)**
   - Configure um proxy reverso para a porta 8000
   - Isso permitirá acesso via porta 80/443

## Configurações Importantes

### Google Sheets
- A planilha deve estar compartilhada com: `sitedeprecosml@site-de-precos-ml.iam.gserviceaccount.com`
- A aba deve se chamar "00 - Precificacao"
- Estrutura das colunas:
  - id
  - nomeProduto
  - custoProduto
  - custosExtras
  - aliquotaImpostos
  - taxaClassico
  - taxaPremium
  - custoFreteVendedor
  - timestampCriacao
  - timestampAtualizacao
  - link do anuncio

### Formatação de Valores
- Use vírgula como separador decimal (ex: 108,00)
- O sistema detecta automaticamente valores mal formatados

## Solução de Problemas

### Erro de credenciais do Google Sheets
- Verifique se o arquivo `credentials.json` está no local correto
- Confirme se a planilha está compartilhada com o email correto

### Erro de dependências
- Certifique-se de que todas as dependências do `requirements.txt` foram instaladas
- Use Python 3.11 conforme especificado no `runtime.txt`

### Erro de CORS
- A aplicação já está configurada para aceitar requisições de qualquer origem
- Se ainda houver problemas, verifique as configurações do servidor

## Suporte

Se encontrar problemas durante o deploy, verifique:
1. Logs da aplicação na plataforma escolhida
2. Se todos os arquivos foram enviados corretamente
3. Se as configurações estão corretas
4. Se a planilha do Google Sheets está acessível

## URLs de Referência

- Render.com: https://render.com
- PythonAnywhere: https://www.pythonanywhere.com
- Railway.app: https://railway.app
- Planilha do Google Sheets: https://docs.google.com/spreadsheets/d/19gHN2k-yrWWQR4Q2xdJLJVqUsuCvZkbRpbJ6HeLljMw/edit

