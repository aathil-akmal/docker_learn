from flask import Flask, request, jsonify
import sys

app = Flask(__name__)

# Winning combinations
LINES = [
    (0, 1, 2),
    (3, 4, 5),
    (6, 7, 8),
    (0, 3, 6),
    (1, 4, 7),
    (2, 5, 8),
    (0, 4, 8),
    (2, 4, 6)
]


# Check winner
def find_winner(board):
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]

    if all(board):
        return "draw"

    return None


# Home page
@app.route("/")
def home():
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    return PAGE.replace("PY_VERSION", version)


# Check game result
@app.route("/check", methods=["POST"])
def check():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    board = data.get("board")

    if (
        not isinstance(board, list)
        or len(board) != 9
        or any(cell not in ("", "X", "O") for cell in board)
    ):
        return jsonify({"error": "Invalid board"}), 400

    result = find_winner(board)

    if result in ("X", "O"):
        message = f"{result} wins! 🎉"
    elif result == "draw":
        message = "It's a draw!"
    else:
        message = None

    return jsonify({
        "done": result is not None,
        "message": message
    })


# HTML + CSS + JavaScript
PAGE = """
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>XO Game</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            background: #111;
            color: white;
            font-family: Arial, sans-serif;
            text-align: center;
        }

        .container {
            padding-top: 45px;
        }

        h1 {
            font-size: 24px;
            margin-bottom: 28px;
        }

        #status {
            font-size: 16px;
            font-weight: bold;
            margin-bottom: 26px;
        }

        #board {
            display: grid;
            grid-template-columns: repeat(3, 65px);
            gap: 5px;
            justify-content: center;
            margin: 0 auto 12px;
        }

        .cell {
            width: 65px;
            height: 65px;
            background: #222;
            border: none;
            border-radius: 8px;
            color: white;
            font-size: 32px;
            font-weight: bold;
            cursor: pointer;
        }

        .cell:hover {
            background: #303030;
        }

        .reset {
            background: #eee;
            color: black;
            border: 1px solid #aaa;
            border-radius: 6px;
            padding: 5px 16px;
            font-size: 12px;
            cursor: pointer;
        }

        .reset:hover {
            background: white;
        }

        .version {
            margin-top: 12px;
            color: #777;
            font-size: 10px;
        }
    </style>
</head>

<body>

    <div class="container">

        <h1>XO Game</h1>

        <p id="status">X's turn</p>

        <div id="board"></div>

        <button id="resetBtn" class="reset" onclick="reset()">
            Restart
        </button>

        <p class="version">
            Running on Python PY_VERSION
        </p>

    </div>

    <script>
        let board = Array(9).fill("");
        let turn = "X";
        let over = false;
        let busy = false;

        const boardEl = document.getElementById("board");
        const statusEl = document.getElementById("status");
        const resetBtn = document.getElementById("resetBtn");

        function reset() {
                    if (busy) return;

                    board = Array(9).fill("");
                    turn = "X";
                    over = false;

                    statusEl.textContent = "X's turn";

                    draw();
        }

        function draw() {
            boardEl.innerHTML = "";

            board.forEach((v, i) => {
                const cell = document.createElement("button");

                cell.className = "cell";
                cell.textContent = v;

                cell.disabled = Boolean(v) || over || busy;

                cell.onclick = () => play(i);

                boardEl.appendChild(cell);
            });
        }

        async function play(i) {
            if (over || busy || board[i]) return;

            busy = true;
            resetBtn.disabled = true;

            board[i] = turn;
            draw();

            try {
                const res = await fetch("/check", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ board })
                });

                if (!res.ok) {
                    throw new Error("Server error");
                }

                const data = await res.json();

                if (data.done) {
                    over = true;
                    statusEl.textContent = data.message;
                } else {
                    turn = turn === "X" ? "O" : "X";
                    statusEl.textContent = turn + "'s turn";
                }

            } catch (error) {
                over = true;
                statusEl.textContent =
                    "Connection error. Restart the game.";

                console.error(error);

            } finally {
                busy = false;
                resetBtn.disabled = false;
                draw();
            }
        }

        reset();
    </script>

</body>
</html>
"""


# Start Flask server
if __name__ == "__main__":
    app.run(port=8000, debug=True)
