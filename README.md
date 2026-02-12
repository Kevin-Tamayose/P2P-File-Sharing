# P2P File Sharing System

Este é um projeto de um sistema Peer-to-Peer (P2P) de compartilhamento de arquivos desenvolvido em Python. Ele permite que múltiplos nós (peers) se conectem, descubram uns aos outros, listem arquivos disponíveis na rede e realizem downloads de forma fragmentada (em chunks).O sistema é totalmente descentralizado e utiliza Sockets TCP, Multithreading e sincronização por Relógio Lógico.

## 🚀 Funcionalidades

* **Descoberta Dinâmica de Peers:** Capacidade de obter e atualizar listas de endereços de outros nós ativos na rede.
* **Transferência em Chunks:** Arquivos são divididos em pedaços menores, permitindo o download simultâneo de diferentes fontes.
* **Relógio Lógico:** Implementação de sincronização de eventos entre os peers para manter a consistência das mensagens.
* **Gerenciamento de Estado:** Monitoramento de peers ONLINE e OFFLINE.
* **Estatísticas em Tempo Real:** Monitoramento de tempo de download, progresso e desempenho da rede.
* **Interface via Linha de Comando (CLI):** Menu interativo para controle total das operações.

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.x
* **Comunicação:** Sockets (TCP/IP)
* **Concorrência:** Threads (para lidar com múltiplas conexões simultâneas)
* **Protocolo:** Mensageria customizada via Base64 e Strings formatadas

---

## ✨ Funcionalidades

* **Descoberta Dinâmica de Peers:** Capacidade de obter e atualizar listas de endereços de outros nós ativos na rede.
* **Transferência em Chunks:** Arquivos são divididos em pedaços menores, permitindo o download simultâneo de diferentes fontes.
* **Relógio Lógico:** Implementação de sincronização de eventos entre os peers para manter a consistência das mensagens.
* **Gerenciamento de Estado:** Monitoramento de peers `ONLINE` e `OFFLINE`.
* **Estatísticas em Tempo Real:** Monitoramento de tempo de download, progresso e desempenho da rede.
* **Interface via Linha de Comando (CLI):** Menu interativo para controle total das operações.

---

## 📂 Estrutura de Módulos (Services)

O projeto é organizado de forma modular para facilitar a manutenção:

| Módulo | Descrição |
| :--- | :--- |
| **Clock** | Gerencia o tempo lógico (Relógio de Lamport) do sistema. |
| **Chunk** | Define e controla o tamanho dos fragmentos de arquivos. |
| **Peer** | Gerencia a lista de contatos, sockets ativos e status dos nós. |
| **Comandos** | Implementa as lógicas de `LS` (listar), `DL` (download) e montagem de arquivos. |
| **Estatistica** | Coleta dados de performance das transferências. |
| **Mensagem** | Define o protocolo de comunicação entre os nós. |

---

## 🔧 Configuração e Instalação

### Pré-requisitos

* Python 3.8 ou superior instalado.
* Arquivo `peers.txt` contendo a lista inicial de endereços no formato `IP:Porta`.

### Como executar

Para iniciar um nó, execute o script principal passando os argumentos de rede e diretório:

```bash
python eachare.py <endereço>:<porta> <vizinhos.txt> <diretorio_compartilhado>
```

Nota: Certifique-se de que o diretório especificado existe e que o arquivo peers.txt está devidamente configurado antes de iniciar.

## 🎮 Interface do Usuário (Menu)

Ao iniciar o sistema, as seguintes opções estarão disponíveis:

* **Listar peers:** Exibe os peers conhecidos e permite enviar um HELLO para verificar conectividade.
* **Obter peers:** Solicita a um nó vizinho a lista de outros peers que ele conhece.
* **Listar arquivos locais:** Mostra os arquivos presentes no diretório configurado.
* **Buscar arquivos:** Varre a rede em busca de arquivos disponíveis para download.
* **Exibir estatísticas:** Mostra métricas de desempenho dos downloads realizados.
* **Alterar tamanho de chunk:** Ajusta o tamanho dos fragmentos para otimização da rede.
* **Sair:** Notifica a rede com uma mensagem de BYE e encerra o nó com segurança.

## 📡 Protocolo de Mensagens

O sistema utiliza um protocolo baseado em strings curtas para sinalização e transferência:

### ⚠️ Observações Importantes

Timeout: O servidor possui um timeout de 1 segundo para evitar bloqueios no socket, permitindo que o encerramento do sistema seja responsivo.

Integridade: O sistema utiliza um semáforo lógico para garantir que o arquivo original só seja reconstruído no disco após o recebimento e validação de todos os chunks necessários.