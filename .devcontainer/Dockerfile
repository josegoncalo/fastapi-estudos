FROM python:3.14-slim
# Define a pasta de trabalho dentro do container.
WORKDIR /workspace
# Copia o arquivo de dependências para a imagem.
COPY requirements.txt /tmp/requirements.txt

# Instala as bibliotecas Python.
RUN pip install --no-cache-dir -r /tmp/requirements.txt
# Mantém o container em execução para uso pelo VS Code.
CMD ["sleep", "infinity"]