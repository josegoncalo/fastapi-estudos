from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()


# Classe que representa os dados de um cliente
class Cliente(BaseModel):

    nome: str
    email: str
    idade: int

# Cadastra um cliente
@app.post("/clientes")
def cadastrar_cliente(cliente: Cliente):

    return {
        "mensagem": "Cliente recebido com sucesso!",
        "cliente": cliente
    }