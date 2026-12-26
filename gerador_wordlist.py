import itertools
import sys

def gerar_wordlist():
    print("=== Gerador de Listas de Senhas (.txt) ===")
    
    # 1. Escolha dos caracteres
    caracteres = input("Digite os caracteres permitidos (ex: abc123!@): ")
    if not caracteres:
        print("Erro: Você precisa informar pelo menos um caractere.")
        return

    # Remove caracteres duplicados mantendo a ordem
    caracteres = "".join(dict.fromkeys(caracteres))

    # 2. Tamanho mínimo e máximo
    try:
        tam_min = int(input("Tamanho mínimo da senha: "))
        tam_max = int(input("Tamanho máximo da senha: "))
    except ValueError:
        print("Erro: Digite apenas números inteiros para os tamanhos.")
        return

    if tam_min <= 0 or tam_max < tam_min:
        print("Erro: Tamanhos inválidos.")
        return

    # 3. Nome do arquivo de saída
    nome_arquivo = input("Nome do arquivo de saída (ex: lista.txt): ").strip()
    if not nome_arquivo.endswith(".txt"):
        nome_arquivo += ".txt"

    # 4. Cálculo prévio de segurança (para evitar travar o disco)
    total_senhas = sum(len(caracteres) ** i for i in range(tam_min, tam_max + 1))
    print(f"\nCaracteres únicos ({len(caracteres)}): {caracteres}")
    print(f"Total de combinações a gerar: {total_senhas:,}".replace(",", "."))

    confirmar = input("Deseja continuar e gerar o arquivo? (s/n): ").strip().lower()
    if confirmar != 's':
        print("Operação cancelada.")
        return

    # 5. Geração e gravação no arquivo
    print("\nGerando arquivo, aguarde...")
    try:
        with open(nome_arquivo, "w", encoding="utf-8") as arquivo:
            for tamanho in range(tam_min, tam_max + 1):
                for combinacao in itertools.product(caracteres, repeat=tamanho):
                    arquivo.write("".join(combinacao) + "\n")
        print(f"Concluído! Lista salva com sucesso em: {nome_arquivo}")
    except KeyboardInterrupt:
        print(f"\nInterrompido pelo usuário. O arquivo parcial foi salvo em: {nome_arquivo}")
    except Exception as e:
        print(f"Erro ao salvar o arquivo: {e}")

if __name__ == "__main__":
    gerar_wordlist()

