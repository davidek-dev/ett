# https://aka.ms/vscode-docker-python
FROM python:alpine

# prevent .pyc files in container
ENV PYTHONDONTWRITEBYTECODE=1
# Turns off buffering for easier container logging
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Creates a non-root user with an explicit UID
RUN adduser -u 5678 --disabled-password --gecos "" appuser 

# Copy workspace
COPY BremHH_FlexRott.zip .
RUN unzip BremHH_FlexRott.zip && rm BremHH_FlexRott.zip

COPY requirements.txt .

RUN chown -R appuser /app
USER appuser

RUN python -m pip install -r requirements.txt
COPY --chown=appuser main.py .

# During debugging, this entry point will be overridden. For more information, please refer to https://aka.ms/vscode-docker-python-debug
CMD ["python", "main.py"]
