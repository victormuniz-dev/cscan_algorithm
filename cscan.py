from queue import PriorityQueue
import threading

def wait_for_requests(sem_requests):
    """Bloqueia a thread do escalonador até haver pelo menos uma requisição."""
    sem_requests.acquire()

def seek_and_service(req):
    """Simula o atendimento físico da requisição no disco."""
    print(f"[Disco] Atendendo requisição {req.req_id} na trilha {req.track}")

class Request:
    def __init__(self, track, req_id=None):
        self.track = track
        self.req_id = req_id

    def __lt__(self, other): 
        # Permite que a PriorityQueue ordene as requisições pela menor trilha (track) 
        return self.track < other.track

class CSCANScheduler:
    def __init__(self, max_track): 
        self.max_track = max_track 
        self.head = 0
        self.current_sweep = PriorityQueue() #Requisições da varredura atual
        self.next_sweep = PriorityQueue() #Requisições da próxima varredura
        self.mutex = threading.Lock() # Exclusão mútua nas filas e no head
        self.sem_requests = threading.Semaphore(0) # Semáforo contador de requisições pendentes

    def add_request(self, req):
        """Recebe uma requisição concorrente e a insere na fila correta"""

        with self.mutex:
            # Se a requisição está na trilha atual ou à frente da cabeça
            with self.mutex:
                if req.track >= self.head:
                    self.current_sweep.put(req)
                else:
                    self.next_sweep.put(req)
            self.sem_requests.release()

    def run(self):
        """Loop principal do escalonador C-SCAN"""
        while True:
            # 1. Aguarda até existir pelo menos uma requisição (evita consumo de CPU)
            wait_for_requests(self.sem_requests)

            
            with self.mutex:
                # 2. Realização do wrap-around
                if self.current_sweep.empty():
                    self.current_sweep = self.next_sweep
                    self.next_sweep = PriorityQueue()
                
                req = self.current_sweep.get()
                self.head = req.track

            seek_and_service(req);


    

    

    

    
