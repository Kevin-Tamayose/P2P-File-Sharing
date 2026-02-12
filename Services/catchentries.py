import sys
import os

def processar_argumentos()->dict:
    if len(sys.argv) != 4:
        print("Uso correto: ./eachare <endereco>:<porta> <vizinhos.txt> <diretorio_compartilhado>")
        sys.exit(1)

    else:
        endereco_porta = sys.argv[1]
        arquivo_vizinhos = sys.argv[2]
        diretorio_compartilhado = sys.argv[3]

    # Validando o endereço e a porta
    if ":" not in endereco_porta:
        print("Erro: O formato do endereço deve ser <endereco>:<porta>")
        sys.exit(1)

    endereco, porta = endereco_porta.split(":")
    
    try:
        porta = int(porta)
        if not (1 <= porta <= 65535):
            raise ValueError
    except ValueError:
        print("Erro: A porta deve ser um número entre 1 e 65535.")
        sys.exit(1)

    # Verificando se o arquivo de vizinhos existe
    if not os.path.isfile(arquivo_vizinhos):
        print(f"Erro: O arquivo '{arquivo_vizinhos}' não foi encontrado.")
        sys.exit(1)

    # Verificando se o diretório compartilhado existe
    if not os.path.isdir(diretorio_compartilhado):
        print(f"Erro: O diretório '{diretorio_compartilhado}' não foi encontrado.")
        sys.exit(1)
    

    dicio = {
        "Ip": endereco,
        "Porta": porta,
        "Peers": arquivo_vizinhos,
        "Diretorio":diretorio_compartilhado
    }
    return dicio