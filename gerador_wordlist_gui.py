import itertools
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox


class GeradorWordlistApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Gerador de Wordlist (.txt)")
        self.root.geometry("460x360")
        self.root.resizable(False, False)

        self.gerando = False
        self.cancelar_flag = False

        self._criar_interface()

    def _criar_interface(self):
        pad = {"padx": 12, "pady": 6}
        frame = ttk.Frame(self.root, padding=15)
        frame.pack(fill="both", expand=True)

        # Caracteres permitidos
        ttk.Label(frame, text="Caracteres permitidos (ex: abc123!@):").grid(
            row=0, column=0, columnspan=2, sticky="w", **pad
        )
        self.entry_chars = ttk.Entry(frame, width=48)
        self.entry_chars.grid(row=1, column=0, columnspan=2, sticky="ew", **pad)
        self.entry_chars.bind("<KeyRelease>", lambda e: self.atualizar_estimativa())

        # Tamanho mínimo e máximo
        ttk.Label(frame, text="Tamanho mínimo:").grid(row=2, column=0, sticky="w", **pad)
        self.spin_min = ttk.Spinbox(
            frame, from_=1, to=20, width=10, command=self.atualizar_estimativa
        )
        self.spin_min.set(4)
        self.spin_min.grid(row=2, column=1, sticky="w", **pad)
        self.spin_min.bind("<KeyRelease>", lambda e: self.atualizar_estimativa())

        ttk.Label(frame, text="Tamanho máximo:").grid(row=3, column=0, sticky="w", **pad)
        self.spin_max = ttk.Spinbox(
            frame, from_=1, to=20, width=10, command=self.atualizar_estimativa
        )
        self.spin_max.set(4)
        self.spin_max.grid(row=3, column=1, sticky="w", **pad)
        self.spin_max.bind("<KeyRelease>", lambda e: self.atualizar_estimativa())

        # Estimativa
        self.lbl_info = ttk.Label(
            frame, text="Combinações: 0 | Tamanho estimado: 0 B", foreground="#444"
        )
        self.lbl_info.grid(row=4, column=0, columnspan=2, sticky="w", padx=12, pady=(10, 4))

        # Barra de progresso e status
        self.progress = ttk.Progressbar(frame, mode="determinate", length=400)
        self.progress.grid(row=5, column=0, columnspan=2, sticky="ew", padx=12, pady=6)

        self.lbl_status = ttk.Label(frame, text="Pronto.", foreground="#0a5a0a")
        self.lbl_status.grid(row=6, column=0, columnspan=2, sticky="w", padx=12, pady=4)

        # Botões
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=12)

        self.btn_gerar = ttk.Button(btn_frame, text="Salvar e Gerar", command=self.iniciar_geracao)
        self.btn_gerar.pack(side="left", padx=6)

        self.btn_cancelar = ttk.Button(
            btn_frame, text="Cancelar", command=self.cancelar, state="disabled"
        )
        self.btn_cancelar.pack(side="left", padx=6)

    def _obter_parametros(self):
        chars = "".join(dict.fromkeys(self.entry_chars.get()))
        try:
            t_min = int(self.spin_min.get())
            t_max = int(self.spin_max.get())
        except ValueError:
            return None, None, None
        if t_min <= 0 or t_max < t_min:
            return None, None, None
        return chars, t_min, t_max

    @staticmethod
    def _formatar_bytes(num_bytes):
        for unidade in ["B", "KB", "MB", "GB", "TB"]:
            if num_bytes < 1024.0:
                return f"{num_bytes:.1f} {unidade}"
            num_bytes /= 1024.0
        return f"{num_bytes:.1f} PB"

    def atualizar_estimativa(self):
        chars, t_min, t_max = self._obter_parametros()
        if not chars:
            self.lbl_info.config(text="Combinações: 0 | Tamanho estimado: 0 B")
            return
        total = sum(len(chars) ** i for i in range(t_min, t_max + 1))
        total_bytes = sum((len(chars) ** i) * (i + 1) for i in range(t_min, t_max + 1))
        total_fmt = f"{total:,}".replace(",", ".")
        self.lbl_info.config(
            text=f"Únicos: {len(chars)} | Combinações: {total_fmt} | Est.: {self._formatar_bytes(total_bytes)}"
        )

    def iniciar_geracao(self):
        chars, t_min, t_max = self._obter_parametros()
        if not chars:
            messagebox.showwarning("Aviso", "Informe os caracteres e tamanhos válidos.")
            return

        total = sum(len(chars) ** i for i in range(t_min, t_max + 1))
        if total > 5_000_000:
            resposta = messagebox.askyesno(
                "Atenção",
                f"Isso vai gerar {total:,} senhas e pode ocupar bastante espaço em disco.\nDeseja continuar?".replace(",", "."),
            )
            if not resposta:
                return

        caminho = filedialog.asksaveasfilename(
            title="Salvar wordlist como...",
            defaultextension=".txt",
            filetypes=[("Arquivos de texto", "*.txt"), ("Todos os arquivos", "*.*")],
            initialfile="wordlist.txt",
        )
        if not caminho:
            return

        self.gerando = True
        self.cancelar_flag = False
        self.btn_gerar.config(state="disabled")
        self.btn_cancelar.config(state="normal")
        self.progress["value"] = 0
        self.progress["maximum"] = total
        self.lbl_status.config(text="Gerando...", foreground="#b36b00")

        thread = threading.Thread(
            target=self._executar_geracao,
            args=(chars, t_min, t_max, total, caminho),
            daemon=True,
        )
        thread.start()

    def _executar_geracao(self, chars, t_min, t_max, total, caminho):
        geradas = 0
        lote = 5000
        try:
            with open(caminho, "w", encoding="utf-8") as arquivo:
                for tamanho in range(t_min, t_max + 1):
                    for combinacao in itertools.product(chars, repeat=tamanho):
                        if self.cancelar_flag:
                            self.root.after(0, self._finalizar, f"Cancelado ({geradas} salvas).", "#a00")
                            return
                        arquivo.write("".join(combinacao) + "\n")
                        geradas += 1
                        if geradas % lote == 0:
                            self.root.after(0, self._atualizar_progresso, geradas, total)
            self.root.after(0, self._atualizar_progresso, total, total)
            self.root.after(0, self._finalizar, f"Concluído! {geradas:,} senhas salvas.".replace(",", "."), "#0a5a0a")
        except Exception as e:
            self.root.after(0, self._finalizar, f"Erro: {e}", "#a00")

    def _atualizar_progresso(self, atual, total):
        self.progress["value"] = atual
        pct = (atual / total) * 100
        self.lbl_status.config(text=f"Gerando... {pct:.1f}% ({atual:,}/{total:,})".replace(",", "."))

    def _finalizar(self, msg, cor):
        self.gerando = False
        self.btn_gerar.config(state="normal")
        self.btn_cancelar.config(state="disabled")
        self.lbl_status.config(text=msg, foreground=cor)

    def cancelar(self):
        if self.gerando:
            self.cancelar_flag = True


if __name__ == "__main__":
    root = tk.Tk()
    app = GeradorWordlistApp(root)
    root.mainloop()

