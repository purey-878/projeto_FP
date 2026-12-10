import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from uuid import uuid4

from PIL import Image, ImageChops, ImageDraw, ImageOps, ImageTk

from pokemon import PASTA_PROJETO, listar_pokemons, adicionar_pokemon
from battle import atacar


def carregar_foto(pokemon, tamanho, master, circular=False):
    imagem = None
    if len(pokemon) > 8 and pokemon[8]:
        try:
            with Image.open(PASTA_PROJETO / pokemon[8]) as ficheiro:
                imagem = ImageOps.exif_transpose(ficheiro).convert("RGBA")
        except (OSError, ValueError, Image.DecompressionBombError):
            pass

    if not circular:
        if imagem is None:
            return None
        imagem.thumbnail((tamanho, tamanho), Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(imagem, master=master)

    dimensoes = (tamanho, tamanho)
    if imagem is None:
        imagem = Image.new("RGBA", dimensoes, "#405474")
    else:
        imagem = ImageOps.fit(imagem, dimensoes, Image.Resampling.LANCZOS)

    mascara = Image.new("L", (tamanho * 4, tamanho * 4))
    ImageDraw.Draw(mascara).ellipse((0, 0, tamanho * 4 - 1, tamanho * 4 - 1), fill=255)
    mascara = mascara.resize(dimensoes, Image.Resampling.LANCZOS)
    imagem.putalpha(ImageChops.multiply(imagem.getchannel("A"), mascara))
    return ImageTk.PhotoImage(imagem, master=master)


# Displaying all available pokemons
def mostrar_pokemons():
    pokemons = listar_pokemons()

    lista = tk.Toplevel(janela)
    lista.title("Lista de Pokémon")
    lista.geometry("550x500")
    lista.configure(bg="#202c46")

    tk.Label(
        lista,
        text="LISTA DE POKÉMON",
        font=("Arial", 22, "bold"),
        fg="#FFCB05",
        bg="#202c46"
    ).pack(pady=20)

    tk.Button(
        lista,
        text="Voltar",
        width=15,
        command=lista.destroy
    ).pack(side="bottom", pady=10)

    painel = tk.Frame(lista, bg="#202c46")
    painel.pack(fill="both", expand=True, padx=20, pady=10)

    estilo = ttk.Style(lista)
    estilo.configure("Pokemon.Treeview", rowheight=58)
    tabela = ttk.Treeview(
        painel, columns=("nome", "tipo", "hp"), style="Pokemon.Treeview"
    )
    barra = ttk.Scrollbar(painel, orient="vertical", command=tabela.yview)
    tabela.configure(yscrollcommand=barra.set)
    barra.pack(side="right", fill="y")
    tabela.pack(side="left", fill="both", expand=True)

    tabela.heading("#0", text="Imagem")
    tabela.heading("nome", text="Nome")
    tabela.heading("tipo", text="Tipo")
    tabela.heading("hp", text="HP")

    tabela.column("#0", width=85, minwidth=85, stretch=False, anchor="center")
    tabela.column("nome", width=150)
    tabela.column("tipo", width=150)
    tabela.column("hp", width=80)

    tabela.fotos = []
    for pokemon in pokemons:
        linha = tabela.insert("", "end", values=(pokemon[0], pokemon[1], pokemon[7]))
        foto = carregar_foto(pokemon, 48, tabela)
        if foto is None:
            tabela.item(linha, text="—")
        else:
            tabela.item(linha, image=foto)
            tabela.fotos.append(foto)

# Interface for adding a new pokemon
def menu_adicionar():
    adicionar = tk.Toplevel(janela)
    adicionar.title("Adicionar Pokémon")
    adicionar.geometry("500x600")
    adicionar.configure(bg="#202c46")

    tk.Label(
        adicionar,
        text="ADICIONAR POKÉMON",
        font=("Arial", 22, "bold"),
        fg="#FFCB05",
        bg="#202c46"
    ).pack(pady=20)

    formulario = tk.Frame(adicionar, bg="#202c46")
    formulario.pack()

    campos = [
        "Nome",
        "Tipo",
        "Ataque normal",
        "Dano normal",
        "Ataque especial",
        "Dano especial",
        "Precisão especial (0-100)",
        "HP"
    ]

    entradas = []

    for i in range(len(campos)):
        tk.Label(
            formulario,
            text=campos[i],
            fg="white",
            bg="#202c46"
        ).grid(row=i, column=0, padx=10, pady=8, sticky="w")

        entrada = tk.Entry(formulario, width=25)
        entrada.grid(row=i, column=1, padx=10, pady=8)

        entradas.append(entrada)

    imagem_escolhida = None
    nome_imagem = tk.StringVar(adicionar, value="Nenhuma imagem selecionada")

    def escolher_imagem():
        nonlocal imagem_escolhida
        caminho = filedialog.askopenfilename(
            parent=adicionar,
            title="Escolher imagem do Pokémon",
            filetypes=[
                ("Imagens", ("*.png", "*.jpg", "*.jpeg", "*.gif", "*.webp")),
                ("Todos os ficheiros", "*")
            ]
        )
        if not caminho:
            return

        try:
            with Image.open(caminho, formats=("PNG", "JPEG", "GIF", "WEBP")) as ficheiro:
                imagem = ImageOps.exif_transpose(ficheiro).convert("RGBA")
                imagem.thumbnail((512, 512), Image.Resampling.LANCZOS)
        except (OSError, ValueError, Image.DecompressionBombError):
            messagebox.showerror(
                "Erro", "Escolhe uma imagem PNG, JPEG, GIF ou WebP válida.",
                parent=adicionar
            )
            return

        imagem_escolhida = imagem
        nome_imagem.set(Path(caminho).name)

    tk.Label(
        formulario, text="Imagem (opcional)", fg="white", bg="#202c46"
    ).grid(row=len(campos), column=0, padx=10, pady=8, sticky="w")
    tk.Button(
        formulario, text="Escolher imagem…", command=escolher_imagem
    ).grid(row=len(campos), column=1, padx=10, pady=8)
    tk.Label(
        formulario, textvariable=nome_imagem, fg="white", bg="#202c46", wraplength=230
    ).grid(row=len(campos) + 1, column=1, padx=10)

    # Saving and validating the pokemon
    def guardar():
        dados = []

        for entrada in entradas:
            dados.append(entrada.get().strip())

        for dado in dados:
            if dado == "" or ";" in dado:
                messagebox.showerror(
                    "Erro",
                    "Preenche todos os campos sem utilizar ';'."
                )
                return

        try:
            dano1 = int(dados[3])
            dano2 = int(dados[5])
            precisao = int(dados[6])
            hp = int(dados[7])

        except ValueError:
            messagebox.showerror(
                "Erro",
                "Introduz números inteiros válidos!"
            )
            return

        if dano1 <= 0 or dano2 <= 0 or hp <= 0:
            messagebox.showerror(
                "Erro",
                "O dano e o HP devem ser positivos!"
            )
            return

        if not 0 <= precisao <= 100:
            messagebox.showerror(
                "Erro",
                "A precisão deve estar entre 0 e 100!"
            )
            return

        caminho_relativo = ""
        caminho_imagem = None
        try:
            if imagem_escolhida is not None:
                caminho_relativo = f"imagens/{uuid4().hex}.png"
                caminho_imagem = PASTA_PROJETO / caminho_relativo
                caminho_imagem.parent.mkdir(exist_ok=True)
                imagem_escolhida.save(caminho_imagem)

            adicionar_pokemon(
                dados[0], dados[1], dados[2], dano1,
                dados[4], dano2, precisao, hp, caminho_relativo
            )
        except OSError:
            if caminho_imagem is not None:
                try:
                    caminho_imagem.unlink(missing_ok=True)
                except OSError:
                    pass
            messagebox.showerror(
                "Erro", "Não foi possível guardar o Pokémon.",
                parent=adicionar
            )
            return

        messagebox.showinfo(
            "Sucesso",
            "Pokémon adicionado com sucesso!",
            parent=adicionar
        )

        adicionar.destroy()

    tk.Button(
        adicionar,
        text="Guardar",
        width=20,
        command=guardar
    ).pack(pady=10)

    tk.Button(
        adicionar,
        text="Voltar",
        width=20,
        command=adicionar.destroy
    ).pack(pady=5)


# Pokemon selection interface
def menu_jogar():
    pokemons = listar_pokemons()

    if len(pokemons) == 0:
        messagebox.showerror("Erro", "Não existem Pokémon!")
        return

    selecao = tk.Toplevel(janela)
    selecao.title("Escolher Pokémon")
    selecao.geometry("500x400")
    selecao.configure(bg="#202c46")

    tk.Label(
        selecao,
        text="ESCOLHE O TEU POKÉMON",
        font=("Arial", 20, "bold"),
        fg="#FFCB05",
        bg="#202c46"
    ).pack(pady=25)

    nomes = []

    for pokemon in pokemons:
        nomes.append(pokemon[0])

    # Player 1
    tk.Label(
        selecao,
        text="Jogador 1",
        font=("Arial", 14),
        fg="white",
        bg="#202c46"
    ).pack(pady=5)

    jogador1 = ttk.Combobox(
        selecao,
        values=nomes,
        state="readonly"
    )
    jogador1.pack(pady=5)

    # Player 2
    tk.Label(
        selecao,
        text="Jogador 2",
        font=("Arial", 14),
        fg="white",
        bg="#202c46"
    ).pack(pady=5)

    jogador2 = ttk.Combobox(
        selecao,
        values=nomes,
        state="readonly"
    )
    jogador2.pack(pady=5)

    # Starting the battle
    def comecar():
        if jogador1.current() == -1 or jogador2.current() == -1:
            messagebox.showerror(
                "Erro", "Ambos os jogadores devem escolher um Pokémon!",
                parent=selecao
            )
            return

        pokemon1 = pokemons[jogador1.current()]
        pokemon2 = pokemons[jogador2.current()]
        selecao.destroy()
        menu_batalha(pokemon1, pokemon2)

    tk.Button(selecao, text="Iniciar Batalha", width=25, height=2,
              command=comecar).pack(pady=20)
    tk.Button(selecao, text="Voltar", width=20,
              command=selecao.destroy).pack(pady=5)


# Battle interface
def menu_batalha(pokemon1, pokemon2):
    batalha = tk.Toplevel(janela)
    batalha.title("Pokémon Battle Arena")
    batalha.geometry("650x590")
    batalha.configure(bg="#202c46")

    hp1 = int(pokemon1[7])
    hp2 = int(pokemon2[7])

    turno = 1

    tk.Label(
        batalha,
        text="BATTLE ARENA",
        font=("Arial", 26, "bold"),
        fg="#FFCB05",
        bg="#202c46"
    ).pack(pady=20)

    # Players container
    jogadores = tk.Frame(batalha, bg="#202c46")
    jogadores.pack(pady=10)

    # Player 1
    frame1 = tk.Frame(jogadores, bg="#202c46")
    frame1.grid(row=0, column=0, padx=35)

    tk.Label(
        frame1,
        text="Jogador 1",
        fg="white",
        bg="#202c46"
    ).pack()

    tk.Label(
        frame1,
        text=pokemon1[0],
        font=("Arial", 20, "bold"),
        fg="#90CAFF",
        bg="#202c46"
    ).pack()

    barra1 = ttk.Progressbar(
        frame1,
        length=200,
        maximum=hp1,
        value=hp1
    )
    barra1.pack(pady=10)

    label_hp1 = tk.Label(
        frame1,
        text=f"{hp1}/{pokemon1[7]} HP",
        fg="white",
        bg="#202c46"
    )
    label_hp1.pack()

    # Player 2
    frame2 = tk.Frame(jogadores, bg="#202c46")
    frame2.grid(row=0, column=1, padx=35)

    tk.Label(
        frame2,
        text="Jogador 2",
        fg="white",
        bg="#202c46"
    ).pack()

    tk.Label(
        frame2,
        text=pokemon2[0],
        font=("Arial", 20, "bold"),
        fg="#FF9999",
        bg="#202c46"
    ).pack()

    barra2 = ttk.Progressbar(
        frame2,
        length=200,
        maximum=hp2,
        value=hp2
    )
    barra2.pack(pady=10)

    label_hp2 = tk.Label(
        frame2,
        text=f"{hp2}/{pokemon2[7]} HP",
        fg="white",
        bg="#202c46"
    )
    label_hp2.pack()

    retratos = []
    tamanho_retrato = 112
    for barra, pokemon in ((barra1, pokemon1), (barra2, pokemon2)):
        moldura = tk.Frame(
            barra.master, width=tamanho_retrato + 8, height=tamanho_retrato,
            bg="#202c46"
        )
        moldura.pack(before=barra, pady=(8, 0))
        foto = carregar_foto(pokemon, tamanho_retrato, moldura, circular=True)
        retrato = tk.Label(moldura, image=foto, bg="#202c46", bd=0)
        retrato.foto = foto
        retrato.place(relx=0.5, rely=0.5, anchor="center")
        retratos.append(retrato)

    animacoes = {}
    deslocamentos = (3, -3, 2, -2, 1, 0)
    intervalo_animacao = 30

    def tremer_retrato(retrato):
        if retrato in animacoes:
            janela.after_cancel(animacoes.pop(retrato))

        def animar(indice):
            if not retrato.winfo_exists():
                animacoes.pop(retrato, None)
                return

            retrato.place_configure(x=deslocamentos[indice])
            if indice + 1 < len(deslocamentos):
                animacoes[retrato] = janela.after(intervalo_animacao, animar, indice + 1)
            else:
                animacoes.pop(retrato, None)

        animar(0)

    # Battle messages
    mensagem = tk.Label(
        batalha,
        text="A batalha começou!",
        font=("Arial", 12),
        fg="white",
        bg="#202c46",
        wraplength=600
    )
    mensagem.pack(pady=20)

    label_turno = tk.Label(
        batalha,
        text="Turno do Jogador 1",
        font=("Arial", 16, "bold"),
        fg="#FFCB05",
        bg="#202c46"
    )
    label_turno.pack(pady=10)

    # Executing an attack
    def realizar_ataque(escolha):
        nonlocal hp1, hp2, turno

        if turno == 1:
            pokemon_atual = pokemon1

            dano = atacar(pokemon1, escolha)
            hp2 = max(0, hp2 - dano)

            turno = 2

        else:
            pokemon_atual = pokemon2

            dano = atacar(pokemon2, escolha)
            hp1 = max(0, hp1 - dano)

            turno = 1

        # Getting the attack name
        if escolha == 1:
            nome_ataque = pokemon_atual[2]
        else:
            nome_ataque = pokemon_atual[4]

        # Displaying the attack result
        if dano == 0:
            mensagem.config(
                text=f"{pokemon_atual[0]} falhou o ataque!"
            )
        else:
            mensagem.config(
                text=f"{pokemon_atual[0]} utilizou {nome_ataque}!\n"
                     f"Causou {dano} de dano!"
            )
            if dano > 0:
                tremer_retrato(retratos[turno - 1])

        # Updating health bars
        barra1.config(value=hp1)
        barra2.config(value=hp2)

        label_hp1.config(
            text=f"{hp1}/{pokemon1[7]} HP"
        )

        label_hp2.config(
            text=f"{hp2}/{pokemon2[7]} HP"
        )

        # Checking the winner
        if hp1 == 0:
            terminar_batalha(2)
            return

        if hp2 == 0:
            terminar_batalha(1)
            return

        atualizar_turno()

    # Updating the current player's attacks
    def atualizar_turno():
        label_turno.config(
            text=f"Turno do Jogador {turno}"
        )

        if turno == 1:
            pokemon_atual = pokemon1
        else:
            pokemon_atual = pokemon2

        botao1.config(
            text=f"{pokemon_atual[2]}\n"
                 f"Dano: {pokemon_atual[3]}"
        )

        botao2.config(
            text=f"{pokemon_atual[4]}\n"
                 f"Dano: {pokemon_atual[5]} | "
                 f"Precisão: {pokemon_atual[6]}%"
        )

    # Ending the battle
    def terminar_batalha(vencedor):
        botao1.config(state="disabled")
        botao2.config(state="disabled")

        label_turno.config(
            text=f"Jogador {vencedor} venceu!"
        )

        def mostrar_vencedor():
            if batalha.winfo_exists():
                messagebox.showinfo(
                    "Fim da batalha",
                    f"Jogador {vencedor} venceu!",
                    parent=batalha
                )

        janela.after(len(deslocamentos) * intervalo_animacao, mostrar_vencedor)

    # Attack buttons
    ataques = tk.Frame(batalha, bg="#202c46")
    ataques.pack(pady=15)

    botao1 = tk.Button(
        ataques,
        width=25,
        height=3,
        command=lambda: realizar_ataque(1)
    )
    botao1.grid(row=0, column=0, padx=10)

    botao2 = tk.Button(
        ataques,
        width=25,
        height=3,
        command=lambda: realizar_ataque(2)
    )
    botao2.grid(row=0, column=1, padx=10)

    tk.Button(
        batalha,
        text="Voltar ao Menu",
        width=20,
        command=batalha.destroy
    ).pack(pady=10)

    atualizar_turno()

# Game instructions
def como_jogar():
    messagebox.showinfo(
        "Como Jogar",
        "Cada jogador escolhe um Pokémon.\n"
        "Os jogadores atacam alternadamente.\n"
        "O ataque normal acerta sempre.\n"
        "O ataque especial pode falhar conforme a precisão.\n"
        "Ganha quem reduzir o HP do adversário a zero.",
        parent=janela
    )


# Creating the main window
if __name__ == "__main__":
    janela = tk.Tk()
    janela.title("Pokémon Battle")
    janela.geometry("500x550")
    janela.resizable(False, False)
    janela.configure(bg="#202c46")

    # Game title
    titulo = tk.Label(
        janela,
        text="POKÉMON",
        font=("Arial", 36, "bold"),
        fg="#FFCB05",
        bg="#202c46"
    )
    titulo.pack(pady=(30, 0))

    subtitulo = tk.Label(
        janela,
        text="BATTLE ARENA",
        font=("Arial", 18, "bold"),
        fg="white",
        bg="#202c46"
    )
    subtitulo.pack(pady=(0, 30))

    # Main menu buttons
    tk.Button(
        janela,
        text="Jogar",
        width=25,
        height=2,
        command=menu_jogar
    ).pack(pady=8)
    tk.Button(
        janela,
        text="Adicionar Pokémon",
        width=25,
        height=2,
        command=menu_adicionar
    ).pack(pady=8)
    tk.Button(
        janela,
        text="Listar Pokémon",
        width=25,
        height=2,
        command=mostrar_pokemons
    ).pack(pady=8)

    tk.Button(janela, text="Como Jogar", width=25, height=2, command=como_jogar).pack(pady=8)

    tk.Button(janela, text="Sair", width=25, height=2,
              command=janela.destroy).pack(pady=8)

    # Keeping the window open
    janela.mainloop()
