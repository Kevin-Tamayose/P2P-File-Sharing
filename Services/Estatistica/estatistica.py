import time

class Estatisticas:
    def __init__(self):
        self.downloads = []
        self.qntDownloads = 0
        self.numips = 0
        self.timer = 0.0
        self.listatemp = []
        self.boolDownloadIniciado = False

    def inicilizaDownload(self, qntIndices, numips, tamarquivo)->None:
        self.listatemp = [0.0] * qntIndices
        self.numips = numips
        self.tamarquivo = tamarquivo
        self.boolDownloadIniciado = True

    def iniciaTimerDownloadChunk(self,i)-> None:
        self.listatemp[i] = time.time()

    def finalTimerDownloadChunk(self, i) -> None:
        self.listatemp[i] = time.time() - self.listatemp[i]

    def finaldownload(self, tamChunk: int) -> None:
        if not self.boolDownloadIniciado:
            print("Download não iniciado. Inicie o download primeiro.")
            return
        media = sum(self.listatemp) / len(self.listatemp) if self.listatemp else 0
        desvio = (sum((x - media) ** 2 for x in self.listatemp) / len(self.listatemp)) ** 0.5 if self.listatemp else 0
        self.downloads.append((tamChunk, self.numips, self.tamarquivo, self.qntDownloads, media, desvio))
        self.qntDownloads += 1
        self.listatemp.clear()
        self.boolDownloadIniciado = False

    def printEstatisticas(self) -> int :
        print(f"{'Tam. chunk':>10} | {'N peers':>7} | {'Tam. arquivo':>12} | {'N':>3} | {'Tempo [s]':>10} | {'Desvio':>8}")
        for i in self.downloads:
            print(f"{i[0]:10} | {i[1]:7} | {i[2]:12} | {i[3]:3} | {i[4]:10.5f} | {i[5]:8.5f}")