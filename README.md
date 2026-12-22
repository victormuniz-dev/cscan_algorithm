# Escalonador de Disco C-SCAN

Simulação em Python do algoritmo de escalonamento de disco C-SCAN, com suporte a requisições concorrentes.

![repo image](image_repo.jpeg)

## O que é o C-SCAN?

No C-SCAN (*Circular SCAN*), a cabeça do disco atende as requisições em **um único sentido**, da menor para a maior trilha. Ao chegar ao fim, ela volta ao início e começa uma nova varredura, sem atender nada no retorno.

Isso torna o tempo de espera mais uniforme do que no SCAN, que atende nos dois sentidos.

> Nesta implementação, a cabeça vai da última requisição pendente direto para a menor trilha da próxima varredura, sem percorrer o disco até o limite. Essa variação é conhecida como **C-LOOK**.

## Uso da PriorityQueue

A `PriorityQueue` funciona como um *min-heap*: sempre retorna primeiro a requisição de menor trilha. Isso é definido pelo método `__lt__` da classe `Request`.

São usadas duas filas:

- `current_sweep`: requisições na posição da cabeça ou à frente dela (`track >= head`).
- `next_sweep`: requisições que ficaram para trás, atendidas na próxima varredura.

Como a fila atual só recebe trilhas que a cabeça ainda não ultrapassou, a menor delas é sempre a mais próxima no sentido do movimento. Quando a fila atual esvazia, `next_sweep` passa a ser a atual (*wrap-around*).

## Concorrência

Várias threads podem adicionar requisições enquanto o escalonador executa em outra.

- **Lock (`mutex`)**: protege as filas e a posição da cabeça. Embora a `PriorityQueue` já seja *thread-safe*, o lock garante que comparar com `head`, inserir e trocar as filas não se intercalem.
- **Semáforo (`sem_requests`)**: conta as requisições pendentes. `add_request` faz `release()` e o escalonador faz `acquire()`, ficando bloqueado sem gastar CPU quando não há trabalho.

O atendimento (`seek_and_service`) acontece fora do lock, então novas requisições podem chegar durante o acesso ao disco.

## Exemplo de uso

```python
scheduler = CSCANScheduler(max_track=199)
threading.Thread(target=scheduler.run, daemon=True).start()

for i, track in enumerate([98, 183, 37, 122, 14]):
    scheduler.add_request(Request(track, req_id=i))

time.sleep(1)  # requer "import time"
```
