FROM python:3.11.2-slim

# RUN apt-get install libmagic1
# System dependencies
RUN apt-get update && apt-get install -y \
    libmagic1 \
    && rm -rf /var/lib/apt/lists/*
    
WORKDIR /messenger
COPY ./requirements.txt .

RUN pip install --no-cache-dir --no-cache-dir --trusted-host=pypi.python.org --trusted-host=pypi.org --trusted-host=files.pythonhosted.org --upgrade -r requirements.txt
COPY . .
# CMD alembic upgrade head && uvicorn main:app --host=0.0.0.0 --port 8004 --reload
CMD alembic upgrade head && uvicorn main:app --host=0.0.0.0 --port 8004 --workers 1 --ws websockets

