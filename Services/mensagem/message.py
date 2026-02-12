def message(ip:str,port:int, clock:int, tipo:str, parametros = None): 
    try:
        tipos_validos = ["HELLO", "BYE", "GET_PEERS", "PEER_LIST", "LS", "LS_LIST", "DL", "FILE"]
        if tipo not in tipos_validos:
            raise ValueError(f"Erro: O tipo da mensagem não está no arranjo: '{tipo}'")

        padrao = f"{ip}:{port} {clock} {tipo}"
        # Tipos sem parâmetros
        if tipo in ["HELLO", "BYE", "LS"]:
            return padrao

        # Tipos especiais FILE e DL - sem número de parâmetros
        if tipo in ["FILE", "DL"]:
            if isinstance(parametros, dict):
                return f"{padrao} {' '.join(map(str, parametros.values()))}"
            elif isinstance(parametros, list):
                return f"{padrao} {' '.join(map(str, parametros))}"
            elif parametros:
                return f"{padrao} {parametros}"
            else:
                return padrao

        # Para os demais tipos com parâmetros
        if parametros:
            if isinstance(parametros, list):
                return f"{padrao} {len(parametros)} {' '.join(map(str, parametros))}"
            elif isinstance(parametros, dict):
                return f"{padrao} {len(parametros)} {' '.join(map(str, parametros.values()))}"
            else:
                return f"{padrao} {parametros}"

        return padrao

    except ValueError as e:
        #Pode tentar converter depois, ex: ver se o tipo foi digitado errado 
        print(f"Exceção levantada ao Formatar Mensagem: {e}")