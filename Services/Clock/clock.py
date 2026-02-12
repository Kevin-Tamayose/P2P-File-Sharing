class Clock:
    def __init__(self):
        self.value = 0 

    def incrementvalue(self):
        self.value += 1
        print(f"=> Atualizando relogio para {self.value}")
        return

    def getval(self) -> int :
        self.value += 1
        print(f"=> Atualizando relogio para {self.value}")
        return self.value

    def getvalSemReduzir(self) -> int: 
        return self.value
    
    def compareClocks(self,clockresp): 
        if clockresp > self.value:
            self.value = clockresp
        self.value += 1
        print(f"=> Atualizando relogio para {self.value}")
        return 