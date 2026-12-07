import json
import socket
import threading

HOST = "127.0.0.1"
PORT = 5000


def receive_messages(server):
    """Continuously display updates sent by the server."""
    with server.makefile("r") as reader:
        for line in reader:
            message = json.loads(line)

            if message["type"] == "joined":
                print(f"You are Player {message['player_index'] + 1}.")


            elif message["type"] == "state":

                if message["game_over"]:
                    print(f"\nGame over — {message['winner']} wins!")

                    continue

                print("\n--- Game state ---")

                print(f"Current player: Player {message['current_player'] + 1}")

                hand = message["your_hand"]

                print("Your hand:")

                for index, card in enumerate(hand):
                    suit = f" of {card['suit']}" if card["suit"] else ""

                    print(f"  {index}: {card['rank']}{suit}")

                if message["previous_play"]:

                    print(f"Cards to beat: {message['previous_play']}")

                else:

                    print("You are leading this trick.")


            elif message["type"] == "error":

                print(f"\nInvalid move: {message['message']}")


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.connect((HOST, PORT))
    print("Connected. Waiting for the other players...")

    # Keep listening while this main thread waits for your input.
    threading.Thread(
        target=receive_messages,
        args=(server,),
        daemon=True,
    ).start()

    while True:
        command = input("\nMove: ").strip().lower()

        if command == "quit":
            server.close()
            return

        if command == "reset":
            message = {"type": "reset"}

        elif command == "pass":
            message = {"type": "pass"}

        else:
            try:
                indexes = [int(value.strip()) for value in command.split(",")]
                message = {"type": "play", "card_indexes": indexes}
            except ValueError:
                print("Enter card indexes like 0, 2, 4; or type pass.")
                continue

        server.sendall((json.dumps(message) + "\n").encode())


if __name__ == "__main__":
    main()