# Guia de Deploy Permanente - Calculadora de Precificação do Mercado Livre

Este guia fornece instruções detalhadas para implantar a Calculadora de Precificação do Mercado Livre em diferentes plataformas de hospedagem.

## Opção 1: Deploy no Render.com (Recomendado)

O Render.com oferece uma maneira simples e gratuita de hospedar aplicações web Python/Flask.

### Passo a passo:

1. **Crie uma conta no Render.com**
   - Acesse [render.com](https://render.com) e crie uma conta gratuita

2. **Crie um novo Web Service**
   - No dashboard, clique em "New" e selecione "Web Service"
   - Escolha "Deploy from my computer" ou "Upload files"

3. **Configure o serviço**
   - **Nome**: `calculadora-ml` (ou outro nome de sua preferência)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `cd src && gunicorn app:app`
   - **Plano**: Free (gratuito)

4. **Configuração avançada**
   - Em "Advanced" > "Environment Variables", adicione qualquer variável de ambiente necessária
   - Não é necessário adicionar variáveis de ambiente para este projeto

5. **Deploy**
   - Clique em "Create Web Service"
   - Aguarde o processo de build e deploy (pode levar alguns minutos)
   - Após concluído, você receberá um URL permanente para acessar sua aplicação

## Opção 2: Deploy no PythonAnywhere

O PythonAnywhere é uma plataforma especializada em hospedagem Python com plano gratuito.

### Passo a passo:

1. **Crie uma conta no PythonAnywhere**
   - Acesse [pythonanywhere.com](https://www.pythonanywhere.com) e crie uma conta gratuita

2. **Faça upload dos arquivos**
   - No dashboard, vá para a seção "Files"
   - Crie um diretório para seu projeto (ex: `calculadora-ml`)
   - Faça upload de todos os arquivos do projeto

3. **Configure um ambiente virtual**
   - Vá para a seção "Consoles" e inicie um novo console Bash
   - Execute os seguintes comandos:
     ```
     cd calculadora-ml
     python -m venv venv
     source venv/bin/activate
     pip install -r requirements.txt
     ```

4. **Configure o Web App**
   - Vá para a seção "Web"
   - Clique em "Add a new web app"
   - Escolha "Manual configuration" e selecione Python 3.8
   - Configure o caminho para o arquivo WSGI:
     - Edite o arquivo WSGI gerado
     - Comente as linhas do código de exemplo Django
     - Adicione:
       ```python
       import sys
       path = '/home/seuusername/calculadora-ml'
       if path not in sys.path:
           sys.path.append(path)
       
       from src.app import app as application
       ```

5. **Configure os arquivos estáticos**
   - Na seção "Web", vá para "Static Files"
   - Adicione:
     - URL: `/static/`
     - Directory: `/home/seuusername/calculadora-ml/src/static`

6. **Reinicie o Web App**
   - Clique no botão "Reload" para aplicar as alterações
   - Seu site estará disponível em `seuusername.pythonanywhere.com`

## Opção 3: Deploy no Railway.app

O Railway é uma plataforma moderna para deploy de aplicações com plano gratuito limitado.

### Passo a passo:

1. **Crie uma conta no Railway**
   - Acesse [railway.app](https://railway.app) e crie uma conta

2. **Crie um novo projeto**
   - No dashboard, clique em "New Project"
   - Escolha "Deploy from repo" ou "Empty project"

3. **Configure o serviço**
   - Se escolheu "Empty project", adicione um novo serviço com "Deploy from repo" ou "Upload files"
   - Configure as variáveis de ambiente se necessário

4. **Deploy**
   - O Railway detectará automaticamente que é uma aplicação Python/Flask
   - O deploy será iniciado automaticamente
   - Após concluído, clique em "Settings" e depois em "Generate Domain" para obter um URL público

## Observações Importantes

- **Credenciais**: Certifique-se de que o arquivo `credentials.json` está incluído no deploy
- **Planilha do Google Sheets**: Verifique se a planilha está compartilhada com o email da conta de serviço
- **Estrutura de Arquivos**: Mantenha a estrutura de diretórios conforme fornecida no pacote de deploy
- **Logs**: Em caso de problemas, verifique os logs da plataforma de hospedagem para identificar erros

## Solução de Problemas Comuns

1. **Erro "Application Error" ou "Internal Server Error"**
   - Verifique os logs da plataforma
   - Certifique-se de que todas as dependências estão instaladas
   - Verifique se o arquivo `credentials.json` está presente e correto

2. **Erro ao acessar a planilha do Google Sheets**
   - Verifique se a planilha está compartilhada com o email da conta de serviço
   - Confirme se o nome da aba está correto no código (`00 - Precificacao`)
   - Verifique se há colunas vazias na planilha que possam causar erros

3. **Arquivos estáticos não carregam**
   - Verifique se a configuração de arquivos estáticos está correta
   - Confirme se os arquivos estão no diretório correto
   - Verifique os caminhos no código Flask
