# Imagem base mínima com Python
FROM python:3.13-alpine

LABEL org.opencontainers.image.title="tp3-app" \
      org.opencontainers.image.description="Aplicacao minima - DR2 TP3 Exercicio 12"

# Diretório de trabalho dentro do container
WORKDIR /app

# Copia a aplicação para a imagem
COPY app.py .

# Executa como usuário sem privilégios
RUN adduser -D -H appuser
USER appuser

EXPOSE 8000
CMD ["python", "-u", "app.py"]
