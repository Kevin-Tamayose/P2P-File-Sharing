import socket
import threading
import sys
import asyncio
import base64

from Services.Clock.clock import Clock
from Services.Chunck.chunk import Chunk
from Services.catchentries import processar_argumentos
from Services.mensagem.message import message
from Services.Comandos.comandos import Files, listFiles, downloadfile, divide_tarefas
from Services.Peer.peer import Peers
from Services.Estatistica.estatistica import Estatisticas

clock =  Clock()
chunk = Chunk()
peers = Peers()
estatisticas = Estatisticas()

encerrar_servidor = False
peer_resposta_event = threading.Event()
semaforoChunksParaBaixar = 0
listarquivos = {}
chunks_arquivo = {}

args = processar_argumentos()

if args is None:
    print("O dicionário é nulo (None).")
    raise ValueError("Erro: o Dicionário de Parâmetros está nulo")

files = Files(args["Diretorio"])

list_peers = []
with open(args["Peers"], "r", encoding="utf-8") as arquivo:
    for linha in arquivo:
        linha = linha.strip()
        if linha:
            list_peers.append(linha)  # Adiciona a linha ao array]
peers.inicializar_peers(list_peers)


def pegarIpDePeerList(lista):
    listaux = []
    for ip in lista:
        ipAtual = ip.split(":")
        listaux.append([ipAtual[0] + ":" + ipAtual[1],ipAtual[2],ipAtual[3]])
    return listaux

def formatalistarquivos(ip,lista):
    for arquivo in lista:
        arquivoat = arquivo.split(":")
        listarquivos[len(listarquivos) + 1] = {"ip": ip, "arquivo": arquivoat[0], "tamanho": arquivoat[1]}
    return

def agrupaips(listarquivos):
    """
    Agrupa os IPs de acordo com o nome do arquivo e tamanho.
    Retorna um dicionário onde a chave é uma tupla (nome, tamanho) e o valor é uma lista de IPs.
    """
    grupos = {}
    
    for item in listarquivos.values():
        chave = (item["arquivo"], item["tamanho"])
        if chave not in grupos:
            grupos[chave] = []
        grupos[chave].append(item["ip"])
    novo_listarquivos = {}
    for i, (chave, ips) in enumerate(grupos.items()):
        novo_listarquivos[i] = {"arquivo": chave[0], "tamanho": chave[1], "ip": ips}
    return novo_listarquivos

def receber_mensagens(servidor_socket):
    global encerrar_servidor
    servidor_socket.settimeout(1)  # Define timeout para evitar bloqueios no accept()
    while not encerrar_servidor:
        try:
            conexao, endereco = servidor_socket.accept()

            # Criar uma thread para lidar com o cliente
            cliente_thread = threading.Thread(target=lidar_com_cliente, args=(conexao,))
            cliente_thread.start()
        except socket.timeout:
            continue  # Continua verificando se precisa encerrar
        except OSError:
            break  # Sai do loop se o socket for fechado

def lidar_com_cliente(conexao):
    global encerrar_servidor
    global peer_resposta_event
    global semaforoChunksParaBaixar
    global chunks_arquivo

    while not encerrar_servidor:
        try:
            mensagem = conexao.recv(1024).decode("utf-8")
            # Se a mensagem for vazia, encerra a conexão
            if not mensagem:
                break  

            lista = mensagem.split(" ")
            if len(lista) > 4:
                argumentos = lista[4:]
                if lista[2] == "FILE":
                    # Mostra apenas os primeiros 30 caracteres do argumento grande (conteúdo do arquivo)
                    argumentos_resumidos = argumentos.copy()
                    if len(argumentos_resumidos) > 2:
                        argumentos_resumidos[2] = argumentos_resumidos[2][:15] + '...' if len(argumentos_resumidos[2]) > 15 else argumentos_resumidos[2]
                    print("Mensagem recebida: " + lista[0] + " " + lista[1] + " " + lista[2] + " " + lista[3] + " " + "\n                                                ".join(map(str, argumentos_resumidos)))
                else:
                    print("Mensagem recebida: " + lista[0] + " " + lista[1] + " " + lista[2] + " " + lista[3] + " " + "\n                                                ".join(map(str, argumentos)))
            else:
                print(f"Mensagem recebida: {mensagem}")
            # Caso o clock da resposta seja maior atualizada para clockrecebido +1
            clockrecebido = int(lista[1])
            clock.compareClocks(clockrecebido)

            if lista[2] != "BYE":
                if lista[0] in peers.peers:
                    peers.atualizar_peer(lista[0], "ONLINE", clock.getvalSemReduzir())
                else:
                    peers.adicionar_peer(lista[0], "ONLINE", clock.getvalSemReduzir())
            
            match lista[2]:
                case "HELLO":
                    continue

                case "BYE":
                    if lista[0] in peers.peers:
                        peers.atualizar_peer(lista[0], "OFFLINE", clock.getvalSemReduzir())
                        peers.fechar_socket(lista[0])
                    else:
                        peers.adicionar_peer(lista[0], "OFFLINE", clock.getvalSemReduzir())

                #Manda de volta a lista de todos os peers conhecidos tirando o do Destinatario
                case "GET_PEERS":
                    peer_recebido = f"{lista[0]}:ONLINE:{str (clock.getvalSemReduzir())}"
                    lista_peers = peers.listar_peers(3)

                    if lista[0] in lista_peers.keys():
                        del lista_peers[lista[0]]

                    mensagem = message(args["Ip"], args["Porta"], clock.getval(), "PEER_LIST", lista_peers)
                    peers.enviar_mensagem(lista[0], mensagem, clock.getvalSemReduzir())
                    peers.fechar_socket(lista[0])


                case "PEER_LIST":
                    #Pega apenas os parametros de uma mensagem
                    peers_recebidos = pegarIpDePeerList(lista[4:]) 

                    #Seta peer_resposta como true
                    if peers_recebidos is None: 
                        peer_resposta_event.set()
                        continue

                    peers_adicionar = []
                    peers_atualizar = []
                    for peer_recebido in peers_recebidos:
                        if peer_recebido[0] in peers.peers.keys():
                            peers_atualizar.append(peer_recebido)
                        else:
                            peers_adicionar.append(peer_recebido)

                    #Não pode inserir diretamente porque isso alteraria o tamanho do array
                    for peers_a in peers_adicionar:
                        peers.adicionar_peer(peers_a[0],peers_a[1], int(peers_a[2]))
                    
                    for peers_a in peers_atualizar:
                        peers.atualizar_peer(peers_a[0], peers_a[1], int(peers_a[2]))
                    
                    peer_resposta_event.set()

                    continue

                case "LS":          
                    messi = listFiles(args["Diretorio"], 0)
                    mensagem = message(args["Ip"], args["Porta"], clock.getval(), "LS_LIST", messi)
                    peers.enviar_mensagem(lista[0], mensagem, clock.getvalSemReduzir())
                    peers.fechar_socket(lista[0])
                    continue
                
                # Popula a lista de arquivos com os arquivos recebidos de cada ip
                case "LS_LIST":
                    formatalistarquivos(lista[0],lista[4:])
                    continue

                case "DL":
                    # Relativo ao nome do arquivo (obs: 1 argumento)
                    messi = files.getChunk(arquivo= lista[3], indice= int(lista[5]), tamanho= int(lista[4]))
                    parametros = [lista[3], messi["Tamanho"], str(lista[5]), messi["Conteudo"]]
                    mensagem = message(args["Ip"], args["Porta"], clock.getval(), "FILE", parametros)
                    peers.enviar_mensagem(lista[0], mensagem, clock.getvalSemReduzir())
                    peers.fechar_socket(lista[0])
                    continue

                case "FILE":
                    # list[6] Relativo ao conteúdo do arquivo em binário e lista[5] é o indice do chunk
                    semaforoChunksParaBaixar -= 1
                    chunks_arquivo[int(lista[5])] = lista[6]
                    estatisticas.finalTimerDownloadChunk(int(lista[5]))
                    if (semaforoChunksParaBaixar <= 0):
                        print("Começando Download do arquivo")
                        # Passa o arquivo inteiro e ordenado pelo indice do chunk para ser baixado 
                        downloadfile(args["Diretorio"],lista[3],chunks_arquivo)
                        chunks_arquivo.clear()
                    continue
                case _:
                    print("Tipo da mensagem não identificada")

        except Exception as e:
            print(f"Erro na conexão: {e}")
            break
    
    conexao.close()

# Criando e iniciando o servidor
try:
    servidor_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor_socket.bind((args["Ip"], args["Porta"]))
    # Permite até 5 conexões pendentes
    servidor_socket.listen(5) 
    print(f"Servidor escutando em {args['Ip']}:{args['Porta']}")

    # Criar a thread para receber mensagens
    thread_servidor = threading.Thread(target=receber_mensagens, args=(servidor_socket,))
    thread_servidor.start()
    

except Exception as e:
    print(f"Falha na criação do Socket de escuta: ,\n Erro: {e}")

while not encerrar_servidor:

    print('''\nEscolha um comando:
    [1] Listar peers
    [2] Obter peers
    [3] Listar arquivos locais
    [4] Buscar arquivos
    [5] Exibir estatisticas
    [6] Alterar tamanho de chunk
    [9] Sair''')
    comando = input().strip()
    saida_sistema = False

    try:
        match comando:
            case "1":
                lista_peers = peers.listar_peers()
                comando = int(input().strip())
                if(comando == 0):
                    continue
                elif(comando > 0):
                    try:
                        if lista_peers[comando] is not None:
                            mensagemHELLO = message(args["Ip"], args["Porta"], clock.getval(), "HELLO")
                            if peers.enviar_mensagem(lista_peers[comando], mensagemHELLO, clock.getvalSemReduzir()):
                                peers.atualizar_peer(lista_peers[comando], "ONLINE", clock.getvalSemReduzir())
                            continue
                    except Exception as e:
                        
                        print(f"Erro ao enviar mensagem: opção {e} é inválida")
                        continue

            case "2":
                lista_peers = peers.listar_peers(1)
                if len(lista_peers) <= 0: continue
                mensagem = message(args["Ip"], args["Porta"], clock.getvalSemReduzir(), "GET_PEERS")

                for ip, val in list(lista_peers.items()):
                    clock.incrementvalue()
                    if peers.enviar_mensagem(ip,mensagem,clock.getvalSemReduzir()):
                        #Espera 8 segundos e checa o boeano peer_resposta
                        if peer_resposta_event.wait(8):
                            print("Peers recebidos")
                            peers.fechar_socket(ip)
                            peer_resposta_event.clear()
                        else:
                            print("Resposta não recebida")
                            peers.atualizar_peer(ip, "OFFLINE", clock.getvalSemReduzir())
                            peers.fechar_socket(ip)
                            peer_resposta_event.clear()
                continue

            case "3":
                listFiles(args["Diretorio"])
                continue

            case "4":
                dictaux= peers.listar_peers(1)

                if not dictaux:
                    print("Nenhum peer encontrado.")
                    continue
                
                semaforoChunksParaBaixar = 0 
                aux = 0
                for ip, value in dictaux.items():
                    if (value["status"] == "ONLINE"):
                        
                        aux += 1
                        mensagem = message(args["Ip"], args["Porta"], clock.getval(), "LS")
                        peers.enviar_mensagem(ip,mensagem, clock.getvalSemReduzir())
                        peers.fechar_socket(ip)
                        threading.Event().wait(1)
                
                if (aux == 0):
                    print("Nenhum peer valido encontrado.")
                    continue
                
                print("\nArquivos encontrados na rede:")
                print(f"      {'Nome':<15} | {'Tamanho':<8} | Peer")
                print(f"[ 0 ] {'<Cancelar>':<15} | {'':<8} |")
                
                #juntar ips caso o tamanho e nome do arquivo sejam iguais
                # print(listarquivos)
                listarquivos = agrupaips(listarquivos)

                # TESTA SE A FORMATAÇÂO BUGA AGORA QUE PODE TER MAIS DE UM IP PARA O MESMO ARQUIVO
                for idx, dados in listarquivos.items():
                    nome = dados["arquivo"]
                    tamanho = dados["tamanho"]
                    peer = dados["ip"]
                    print(f"[ {idx:<2}] {nome:<15} | {tamanho:<8} | {peer}")

                print("\nDigite o numero do arquivo para fazer download:")

                commessi = int(input().strip())

                if(commessi == 0):
                    listarquivos.clear()
                    continue
                    
                elif(commessi > 0): 
                    
                    try:
                        if listarquivos[commessi] is not None:
                            # Quantidade de Chunks que o arquivo será dividido
                            tamanho_chunk = chunk.getchunk()
                            tamanho_arquivo = int(listarquivos[commessi]["tamanho"])
                            numindices = (tamanho_arquivo + tamanho_chunk - 1) // tamanho_chunk
                            semaforoChunksParaBaixar = numindices 


                            numIps = len(listarquivos[commessi]["ip"])
                            estatisticas.inicilizaDownload(numindices,numIps,tamanho_arquivo)

                            def enviar_mensagem_chunk(ip, indices : list) -> list:
                                naoenviados = indices.copy()
                                for i in indices:
                                    parametros = [listarquivos[commessi]["arquivo"], tamanho_chunk, i]
                                    mensagemDL = message(args["Ip"], args["Porta"], clock.getval(), "DL", parametros)
                                    estatisticas.iniciaTimerDownloadChunk(i)
                                    resposta = peers.enviar_mensagem(ip, mensagemDL, clock.getvalSemReduzir())
                                    peers.fechar_socket(ip)

                                    # Se a resposta for False termina o loop pois não conseguiu enviar a mensagem
                                    if not resposta:
                                        continue

                                    naoenviados.remove(i)
                                return naoenviados
                            
                            nome_arquivo = listarquivos[commessi]["arquivo"]
                            print(f"arquivo escolhido {nome_arquivo}")

                            if numIps > 1 :
                                # Divide os chunks de acordo com o numero de ips
                                listachunks = divide_tarefas(list(range(numindices)),numIps)
                                chunksPendentes = []
                                for inPeer, chunksAtribuidos in enumerate(listachunks):
                                    chunksAtribuidos.append(chunksPendentes)
                                    chunksPendentes.clear()
                                    chunksPendentes.append(enviar_mensagem_chunk(listarquivos[commessi]["ip"][inPeer], chunksAtribuidos))

                            else:
                                for i in range(numindices):
                                    parametros = [listarquivos[commessi]["arquivo"], tamanho_chunk, i]
                                    mensagemDL = message(args["Ip"], args["Porta"], clock.getval(), "DL", parametros)
                                    estatisticas.iniciaTimerDownloadChunk(i)
                                    resposta = peers.enviar_mensagem(listarquivos[commessi]["ip"][0], mensagemDL, clock.getvalSemReduzir())
                                    peers.fechar_socket(listarquivos[commessi]["ip"][0])
                                    threading.Event().wait(1)

                                    # Se a resposta for False termina o loop pois não conseguiu enviar a mensagem
                                    if not resposta:
                                        break
                
                    except Exception as e:
                        
                        print(f"Erro ao enviar mensagem: opção {commessi} é inválida, Erro: {e}")
                
                
                listarquivos.clear()
                while(semaforoChunksParaBaixar > 0):  
                    threading.Event().wait(2)

                estatisticas.finaldownload(tamChunk=chunk.getchunk())
                continue
            case "5":
                print("Estatísticas do sistema:")
                estatisticas.printEstatisticas()

            case "6":
                print(f"Digite novo tamanho de chunk(atual = {chunk.getchunk()}) : ")
                comando = input().strip()
                try:
                    val = int(comando)
                    if val <= 0:
                        print("Tamanho de chunk deve ser maior que 0.")
                        continue
                    chunk.setchunck(val)
                except ValueError:
                    print("Valor inválido. Deve ser um número inteiro positivo.")
                    continue

            case "9":
                saida_sistema = True
                raise Exception

            case _:
                print(f"Comando {comando} não reconhecido.")
                continue

    except Exception as e: 
        if saida_sistema:
            print("Saindo...")
        else:
            print(f"Erro: {e}")

        #Mandar Bye para todos
        peers_online = peers.getOnline()
        if peers_online is None: continue

        for peer in peers_online:
            mensagem = message(args["Ip"], args["Porta"], clock.getval(), "BYE", None)
            peers.enviar_mensagem(peer,mensagem, clock.getvalSemReduzir())

        print("Encerrando servidor...")
        encerrar_servidor = True
        thread_servidor.join()
        servidor_socket.close()
        print("Servidor encerrado.")
        if saida_sistema : sys.exit(0)
        else: sys.exit(1)