cat << 'EOF' > README.md
# Gerador de Wordlist (.txt)

Utilitário em Python para geração personalizada de listas de senhas (*wordlists*) em formato `.txt` a partir de um conjunto de caracteres e faixa de tamanhos definidos pelo usuário.

O repositório conta com duas versões independentes:
* **`gerador_wordlist.py`** — Versão em linha de comando (CLI), leve e direta.
* **`gerador_wordlist_gui.py`** — Versão com interface gráfica em **Tkinter**, com estimativa de tamanho em tempo real, barra de progresso, execução em *thread* separada e botão de cancelamento.

## Funcionalidades

* **Remoção automática de duplicatas** nos caracteres informados (mantendo a ordem).
* **Cálculo prévio de segurança** exibindo o total de combinações antes de iniciar a gravação (e estimativa em B/KB/MB/GB/TB na versão GUI).
* **Aviso de volume** para listas muito grandes, evitando consumo acidental de espaço em disco.
* **Execução sem travar** na versão gráfica (processamento em *background* com `threading`).
* **Zero dependências externas** (usa apenas bibliotecas nativas do Python).

## Requisitos

* Python 3.x
* Para a versão gráfica (`gerador_wordlist_gui.py`), o pacote Tkinter deve estar instalado. No Fedora:

```bash
sudo dnf install python3-tkinter

