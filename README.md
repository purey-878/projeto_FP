# Pokémon Battle Arena

Um jogo local de batalhas Pokémon para dois jogadores, desenvolvido em Python com Tkinter. Ataquem à vez, consultem a lista de Pokémon ou adicionem os vossos próprios Pokémon com ataques, pontos de vida (HP) e uma imagem opcional. A interface está em português.

## Iniciar o jogo

Na pasta do projeto, executa o comando abaixo. O jogo requer Python 3.8 ou posterior com Tkinter (Tk 8.6) e usa apenas a biblioteca padrão do Python.

```bash
python3 app.py
```

## Como jogar

1. Seleciona **Jogar**, escolhe um Pokémon para cada jogador e clica em **Iniciar Batalha**.
2. Em cada turno, o jogador escolhe um ataque. O ataque normal acerta sempre. A probabilidade de acertar com o ataque especial depende da sua precisão.
3. Ganha quem reduzir os pontos de vida do Pokémon adversário a zero.

Usa **Listar Pokémon** para consultar a lista ou **Adicionar Pokémon** para adicionar um Pokémon. O jogo guarda a lista em `pokemons.txt` e as imagens importadas na pasta `imagens/`.

## Ficheiros do projeto

- `app.py` apresenta os menus e a interface de batalha.
- `battle.py` calcula o dano dos ataques e determina se os ataques especiais acertam.
- `pokemon.py` lê e guarda os dados dos Pokémon.
