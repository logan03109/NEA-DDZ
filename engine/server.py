import json
import socket
import threading

from engine.game import Game
from engine.player import Player
from engine.player import BotPlayer
import argparse

HOST = "0.0.0.0"  # accept connections from other computers on your network
PORT = 5000

clients = []  # (socket, player_index)
game = None
lock = threading.Lock()


def send(client_socket, message):
    client_socket.sendall((json.dumps(message) + "\n").encode())


def broadcast(message):
    for client_socket, _ in clients:
        send(client_socket, message)


def card_data(card):
    return {
        "rank": card.rank.name,
        "suit": card.suit.name if card.suit else None,
    }


def send_game_state():
    for client_socket, player_index in clients:
        player = game.players[player_index]

        # Only this player receives their own hand.
        send(client_socket, {
            "type": "state",
            "your_hand": [card_data(card) for card in player.hand.cards],
            "current_player": game.current_player_index,
            "previous_play": (
                [card_data(card) for card in game.previous_play.cards]
                if game.previous_play else []
            ),
            "game_over": game.state.value == "finished",
            "winner": game.winner.name if game.winner else None,
        })


def handle_client(client_socket, player_index):
    with client_socket.makefile("r") as reader:
        for line in reader:
            try:
                message = json.loads(line)

                with lock:
                    if message["type"] == "pass":
                        game.pass_turn(player_index)

                    elif message["type"] == "play":
                        indexes = message["card_indexes"]
                        hand = game.players[player_index].hand.cards
                        chosen = [hand[index] for index in indexes]
                        game.play_turn(player_index, chosen)
                    elif message["type"] == "reset":
                        if player_index != 0:
                            raise ValueError("Only Player 1 can reset the game.")

                        game.start_round()
                        game.set_landlord(0)

                    send_game_state()
                    play_bot_turns()

            except (ValueError, KeyError, IndexError) as error:
                send(client_socket, {"type": "error", "message": str(error)})
def play_bot_turns():
    while isinstance(game.current_player, BotPlayer) and game.state.value == "playing":
        bot = game.current_player
        bot_index = game.current_player_index
        selection = bot.choose_play(game.previous_play)

        if selection is None:
            game.pass_turn(bot_index)
        else:
            game.play_turn(bot_index, selection)

        send_game_state()


def main():
    global game

    parser = argparse.ArgumentParser()
    parser.add_argument("--bots", type=int, choices=[0, 1, 2], default=0)
    args = parser.parse_args()

    human_count = 3 - args.bots

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()

    print(f"Waiting for {human_count} human player(s)...")

    while len(clients) < human_count:
        client_socket, address = server.accept()
        player_index = len(clients)
        clients.append((client_socket, player_index))

        send(client_socket, {
            "type": "joined",
            "player_index": player_index,
        })
        print(f"Player {player_index + 1} joined from {address}")

    players = [Player(f"Player {number + 1}") for number in range(human_count)]

    for number in range(args.bots):
        players.append(BotPlayer(f"Bot {number + 1}"))

    game = Game(players)
    game.start_round()
    game.set_landlord(0)
    send_game_state()

    for client_socket, player_index in clients:
        threading.Thread(
            target=handle_client,
            args=(client_socket, player_index),
            daemon=True,
        ).start()

    while True:
        threading.Event().wait()

if __name__ == "__main__":
    main()