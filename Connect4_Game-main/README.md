# Connect4_Game




Group 8 CS3346 Final Project: Battle of the AIs: Connect 4 Tourney






Welcome to the Connect 4 game agents repository!
This is a Connect 4 project with five different AI agents designed to play the classic game Connect 4. Each agent uses a different AI algorithm to decide which moves to make on their turn. All agents share the same board and evaluation function, and can play against either a human opponent or each other.


Requires:
````
Python 3.10+
NumPy
GZip
Pickle
PyGame
````


## Agents


| **Agent Name** | **Filename** | **Metric** |
| --- | --- | --- |
| **Alpha-Beta** | `Connect4AB.py` | depth 2,4,5 |
| **Minimax** | `Connect4Minimax.py` | depth 2 / 4 / 5 |
| **Expectimax** | `Connect4Expectimax.py` | depth 2 / 3 / 4 |
| **MCTS** | `Connect4MCTS.py` | Simulations 100 / 200 / 500 |
| **Q-Learning** | `Connect4QL.py` | Training 500 / 1000 / 2000 |


## Agent Descriptions


The **Monte Carlo Tree Search (MCTS) agent** uses a tree-based search algorithm to explore the game's decision space and select the best moves.


The **Q-learning agent** approximates the Q function and learns from experience. The Q-learning agent uses the MCTS agent to train itself.


The **Minimax agent** searches the game tree up to a fixed depth, assuming the opponent always plays optimally, and returns the move with the best outcome.


The **Alpha-Beta Pruning agent** is a faster version of minimax that prunes branches which cannot affect the final decision, allowing for faster searches.


The **Expectimax agent** averages over the opponent's possible moves instead of assuming optimal play; also use a dataset of known positions at depth 8.


The Minimax, Alpha-Beta Pruning, Expectimax, and Q-learning agents use an Evaluation Function to prioritize moves which win or get the agent closer to winning.


## Runnable Files


| Filename | Description | Runtime |
| --- | --- | --- |
| `Connect4QL.py` | Trains the Q-Learning agent against MCTS (100 simulations) and saves the Q-values to several files including qtable500.dat.gz, qtable1000.dat.gz, qtable2000.dat.gz  | ~20 min |
| `AIVersusRunner.py` | Runs **3,600 AI-vs-AI games** (15 agent-pairing configs, 30 games each), collects stats, and saves them to JSON files. | ~20 min |
| `VisualGamesPlay.py` | Launches a Pygame window to play **AI vs AI** or **Human vs AI**. | ~1 min |
| `python -m http.server 8000`<br>(run inside `Connect4-Group8/`) | Serves the results folder over HTTP so you can view the JSON results / HTML report at `http://localhost:8000/`. | ~30 sec to start |


## Play against AI or watch AI vs AI (How to play)


Run `python VisualGamesPlay.py` and choose **AI vs AI** or **Human vs AI**, choose an agent and a strength for the metric (of the ones provided), and the game opens in a Pygame window.
Then enjoy!


## Disclaimer


This project is not meant to be a criticism of the original repository nor the implementations of the algorithms,
but an extension attempting to identify the effectiveness of several models in the context of Connect 4.
The algorithms are not mathematically perfect or exhaustive. We encourage further exploration and adaptation
of the solvers in our repository, and strongly discourage any foul play in competitive Connect 4 games using our solvers.

