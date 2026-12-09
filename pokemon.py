import pyinputplus as pyip

#adding a new pokemon to the list
# Adding a new pokemon to the list
def adicionar_pokemon(nome, tipo, ataque1, dano1,ataque2, dano2, precisao, hp):

    with open("pokemons.txt", "a") as ficheiro:
        ficheiro.write(f"{nome};{tipo};{ataque1};{dano1};{ataque2};{dano2};{precisao};{hp}\n")
#listing all pokemons in the list
def listar_pokemons():
    pokemons = []

    with open("pokemons.txt", "r") as ficheiro:
        for linha in ficheiro:
            if linha.strip():
                dados = linha.strip().split(";")
                pokemons.append(dados)
   

    return pokemons

def escolher_pokemon(pokemons, jogador):
    print("\nJogador", jogador)

    for i in range(len(pokemons)):
        print(i + 1, "-", pokemons[i][0])

    while True:
        try:
            escolha = int(input("Escolhe um Pokémon: "))

            if 1 <= escolha <= len(pokemons):
                return pokemons[escolha - 1]

            print("Escolha inválida! Tenta novamente.")

        except ValueError:
            print("Introduz um número válido!")

