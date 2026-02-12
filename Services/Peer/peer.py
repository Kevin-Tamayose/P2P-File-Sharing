import socket

class Peers:
    def __init__(self):
        
        self.peers = {}
        self.timeout = 5


    def inicializar_peers(self, list_peers):
        try:
            for ip in list_peers:
                self.adicionar_peer(ip, "OFFLINE")
        except Exception as e:
            print(f"Erro ao inicializar os peers: {e}")
    

    def adicionar_peer(self, ip, status, clock = 0):
        if ip not in self.peers:
            self.peers[ip] = {
                "status": status,
                "clock": clock,
                "socket": None
            }
            print(f"Adicionando novo peer {ip} status {status}")
        else:
            print(f"Peer {ip} já existe.")


    def remover_peer(self, ip):
        if ip in self.peers:
            del self.peers[ip]
        else:
            print(f"Peer {ip} não encontrado.")


    def atualizar_peer(self, ip, status, clock):
        if ip in self.peers:
            # Caso o status do ip seja igual ao status apenas retorna
            if self.peers[ip]["clock"] >= clock: return
            self.peers[ip]["clock"] = clock
            if self.peers[ip]["status"] == status: return
            self.peers[ip]["status"] = status
            if(status == "ONLINE"):
                print(f"Atualizando peer {ip} status ONLINE")
            elif(status == "OFFLINE"):
                print(f"Atualizando peer {ip} status OFFLINE")
        else:
            print(f"Peer {ip} não encontrado.")


    def criar_socket(self, ip):
        if ip in self.peers:
            peer_info = self.peers[ip]
            if peer_info["socket"] is None:
                try:
                    novo_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    novo_socket.settimeout(self.timeout)
                    self.peers[ip]["socket"] = novo_socket
                except socket.error as e:
                    print(f"Erro ao conectar no peer {ip}: {e}")
        else:
            print(f"Peer {ip} não encontrado.")

    #Código serve para mostrar se deve ou nao printar os peers 0 (sim) 1(nao)
    #Ou para pegar peers no formato para enviar peers list (3)
    def listar_peers(self, cod:int = 0):
        match cod:
            case 1:
                return self.peers
            
            case 0:
                print("Lista de peers:")
                print("    [0] Voltar para o menu anterior")
                dict_peers = {}
                if self.peers is not None:
                    for index, (ip, info) in enumerate(self.peers.items(), start=1):
                        status = info["status"]
                        dict_peers[index] = ip
                        print(f"    [{index}] {ip} {status}")
                
                    return dict_peers
                else:
                    print("Nenhum peer registrado.")

            case 3:
                lista_peers = {}
                for ip, info in self.peers.items():
                    stringaux = ip + ":" + info["status"] + ":" + str (info["clock"])
                    lista_peers[ip] = stringaux
                return lista_peers


    def enviar_mensagem(self, ip, mensagem, clock):
        if ip in self.peers:
            peer_alvo = self.peers[ip]

            if peer_alvo["socket"] is None:
                self.criar_socket(ip)
                
            socket_peer = peer_alvo["socket"]

            try:
                if not self.is_socket_connected(socket_peer):
                    destino = ip.split(":")
                    socket_peer.connect((destino[0], int(destino[1])))
                socket_peer.send(mensagem.encode())
                print(f'Encaminhando mensagem "{mensagem}" para {ip}')
                return True
            
            except socket.timeout:
                print(f"Erro ao enviar a mensagem para o peer {ip}: O tempo limite de {self.timeout} segundos foi excedido")
                self.atualizar_peer(ip,"OFFLINE", clock)
                print(f"O peer {ip} está OFFLINE")
                return False
           
            except socket.error as e:
                print(f"Erro ao enviar a mensagem para o peer {ip}: {e}")
                self.atualizar_peer(ip,"OFFLINE", clock)
                print(f"O peer {ip} está OFFLINE")
                return False
           
        else:
            print(f"Peer {ip} não encontrado.")
            return False
        
    def is_socket_connected(self, sock):
        try:
           
            sock.getpeername()
            return True
        except socket.error:
            return False

    def getOnline(self):
        lista= []
        for ip, infos in self.peers.items():
            if(infos["status"] == "ONLINE"):
                lista.append(ip)
        return lista
    
    def fechar_socket(self, ip):

        if ip in self.peers and self.peers[ip]["socket"] is not None:
            socket_alvo = self.peers[ip]["socket"]
            
            try:
                
                if self.is_socket_connected(socket_alvo):
                    socket_alvo.close()
                    self.peers[ip]["socket"] = None  

            except socket.error as e:
                print(f"Erro ao fechar o socket do peer {ip}: {e}")
                self.peers[ip]["socket"] = None 
