import os
import base64


def listFiles(diretorio,boolPrintar: bool = 1):
    try:
        if (boolPrintar == 1):
            os.chdir(diretorio)  # Muda para o diretório especificado
            arquivos = os.listdir()  # Lista os arquivos no diretório atual
            print(f"Arquivos em '{diretorio}':")
            for arquivo in arquivos:
                print(arquivo)
        else:
            os.chdir(diretorio) 
            arquivos = os.listdir()
            listres = []
            for arquivo in arquivos:
                listres.append(f"{arquivo}:{os.path.getsize(arquivo)}")
            return listres

    except FileNotFoundError:
        print("Diretório não encontrado.")

#Retorna o tamanho do arquivo e ele convertido para bits
# def getfile(diretorio) -> dict:
#     """
#     Se 'diretorio' for um arquivo, retorna o dicionário com informações do arquivo.
#     Se 'diretorio' for um diretório, retorna um dicionário com todos os arquivos dentro dele.
#     """
#     with open(diretorio, "rb") as f:
#         conteudo = f.read()

#     # Codifica o conteúdo em Base64 e depois para string
#     conteudo_base64 = base64.b64encode(conteudo).decode("utf-8")

#     return {
#         "Tamanho": os.path.getsize(diretorio),
#         "Nome": diretorio,
#         "Conteudo": conteudo_base64
#     }
# #Exemplo de uso 
# arq = getfile('Files/Peers.txt')
# x= base64.b64decode(arq["Conteudo"])
# print(arq, x)

def downloadfile(destino, nome , binario):
    try:
        os.makedirs(destino, exist_ok=True)
        caminho_arquivo = os.path.join(destino, nome)

        if isinstance(binario, dict):
            with open(caminho_arquivo, 'wb') as f:
                for index in sorted(binario.keys()):
                    chunk = binario[index]
                    dados = base64.b64decode(chunk)
                    f.write(dados)
                print(f"\nDownload do arquivo {nome} finalizado.")
                return
            
        with open(caminho_arquivo, "wb") as f:
            f.write(base64.b64decode(binario))


        print(f"\nDownload do arquivo {nome} finalizado.")
    except Exception as e:
        print("Erro ao baixar arquivo, Erro:", e)

def divide_tarefas(lista, n) -> list[list[any]]:
    tamanho = len(lista)
    tamanho_parte = tamanho // n
    partes = []

    for i in range(n):
        inicio = i * tamanho_parte
        fim = inicio + tamanho_parte if i < n - 1 else tamanho
        partes.append(lista[inicio:fim])

# Conta que o usuário só vai alterar os arquivos do código por meio de downloadfile, sem excluir ou adicionar manualmente
class Files:
    def __init__(self, diretorio):
        self.diretorio = diretorio
        self.attFiles()


    def attFiles(self):
        self.files = [] # Lista os arquivos no diretório ao inicializar
        self.filesbin = {} # Lista os arquivos em binário

        try:
            os.chdir(self.diretorio) 
            arquivos = os.listdir()

            for arquivo in arquivos:
                # Ignora diretórios
                if os.path.isdir(arquivo):
                    continue 
            
                self.files.append(f"{arquivo}:{os.path.getsize(arquivo)}")

                caminho_arquivo = arquivo
                with open(caminho_arquivo, "rb") as f:
                    conteudo = f.read()
                conteudo_base64 = base64.b64encode(conteudo).decode("utf-8")
                self.filesbin[arquivo] = {
                    "Tamanho": os.path.getsize(caminho_arquivo),
                    "Nome": arquivo,
                    "Conteudo": conteudo_base64
                }
                
        except Exception as e:
            print(f"Erro: {e}")


    def listarquivos(self, boolPrintar: bool = 1):
        if len(self.files) <= 0:
            print("Nenhum arquivo encontrado.")
            return
    
        if boolPrintar == 1:
            print(f"Arquivos em '{self.diretorio}':")
            for arquivo in self.files:
                print(arquivo)

        return self.files

    def getfile(self, nome: str):
        if nome not in self.filesbin:
            self.attFiles()
            if nome not in self.filesbin:
                print(f"Arquivo {nome} não encontrado.")
                return None
        
        return self.filesbin[nome]
    

    def getChunk(self, arquivo,  indice , tamanho):
        file = self.getfile(arquivo)
        if file is None:
            print("Arquivo não encontrado.")
            return None
        
        if indice < 0 or indice >= file["Tamanho"]/ tamanho:
            print("Índice fora do intervalo.")
            return None
        
        # Separa chunk com base em indice, o tranforma em string e depois mede o tamanho 
        conteudo_bytes = base64.b64decode(file["Conteudo"])
        chunk_bytes = conteudo_bytes[indice * tamanho : (indice + 1) * tamanho]
        chunk_base64 = base64.b64encode(chunk_bytes).decode("utf-8")
        tamanho_arquivo = len(chunk_bytes)
        return {"Conteudo": chunk_base64, "Tamanho": tamanho_arquivo} 