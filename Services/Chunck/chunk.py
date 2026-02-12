class Chunk:
    def __init__(self):
        self.value = 256 

    def setchunck(self, value: int) -> None:
        self.value = value
        print(f"=> Tamanho de Chunck alterado: {self.value}")

    def getchunk(self) -> int :
        return self.value