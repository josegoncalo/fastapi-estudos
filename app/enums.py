from enum import Enum
# Enumeração que representa as modalidades de curso.
#
# O identificador é utilizado internamente no código.
# O valor é a descrição apresentada ao usuário da API.
class Modalidade(str, Enum):

    PRESENCIAL = "Presencial"

    EAD = "Ensino a Distância"

    HIBRIDO = "Híbrido"
