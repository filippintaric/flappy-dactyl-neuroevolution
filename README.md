# Flappy Dactyl

A Flappy Bird-style game in Python, and a small neural network that learned to play it through neuroevolution. The network, the training and the pixel art are written from scratch with NumPy and Pygame, without a machine learning library or image files.

![The trained network playing, first in the cave look and then in the bird look](docs/ai_playing.gif)

*The trained network playing. Halfway through, the theme button switches from the cave to the bird.*

## Run it

Tested with Python 3.9 on macOS. In the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

| Control | What it does |
|---|---|
| Space | Flap |
| Enter, or the Start/Restart button | Start a round |
| **AI** / **YOU** button | Let the network play, or take over, even mid-round |
| **BIRD** / **CAVE** button | Switch the look |

Rounds the AI helped with don't count towards your best score.

## How the network learns

Each bird is controlled by a network with one hidden layer. On every frame it gets four numbers and decides whether to flap:

- the bird's height
- its vertical speed
- the horizontal distance to the next obstacle
- the vertical distance to the middle of the gap

There are no training examples and no backpropagation. The networks improve by selection:

1. **Play.** 100 networks with random weights play the same course.
2. **Score.** Fitness is the number of frames survived plus 100 for each obstacle passed.
3. **Select.** The best 10 move on unchanged and become the parents.
4. **Breed.** 90 children fill the remaining places. Each weight is copied at random from one of two parents.
5. **Mutate.** Each of a child's weights has a 10% chance of a small random change.

Every generation gets a new course, so a network can't succeed by memorising one. Training stops when a network passes 100 obstacles, or after 200 generations.

## Experiment: does the hidden layer size matter?

I trained networks with 3, 4, 5 and 6 hidden neurons, 60 times each, and counted the generations needed to pass 100 obstacles. Every run had its own random seed and its own courses.

![Generations needed in each of the 60 runs per hidden layer size, with the medians marked](docs/results.svg)

| Hidden neurons | Mean | Median | Standard deviation |
|---|---|---|---|
| 3 | 36.4 | 32 | 16.6 |
| 4 | 36.9 | 34 | 17.8 |
| 5 | 39.0 | 33 | 20.9 |
| 6 | 37.5 | 33.5 | 18.2 |

**I found no significant difference between the sizes.** I compared all six pairs with two-sided Welch t-tests, using permutation p-values and a Holm correction at the 0.05 level. The smallest p-value was 0.46 before the correction.

What this does and doesn't show:

- Chance matters much more than size here. Runs of the same size took anywhere from about 11 to over 100 generations.
- It doesn't prove the sizes are equal. With this much variation, 60 runs per size can reliably detect only differences of about 9 generations or more.
- It measures how fast a network first reaches 100 obstacles, not how well it plays afterwards.

## How good is the trained network?

The included network, `best_network.npz`, has 5 hidden neurons. On 60 courses it hadn't trained on, with games stopped at 200 obstacles, it passed a median of 158.5 and reached 200 in 21 games. It isn't perfect: in its worst game it passed only one.

It was trained with an earlier version of the script that kept going after the first network reached 100 obstacles. Four networks from the current version, which stops there, had medians between 14 and 29 on the same courses. That suggests stopping at 100 is too early for a reliable player, but five networks are too few to be sure.

## Train your own

```bash
python train.py        # train each size in HIDDEN_SIZES and save the best networks
python experiment.py   # repeat the experiment: 240 runs, about 12 minutes on my laptop
python analyze.py      # print the statistics from results.csv
```

`experiment.py` skips runs that are already in `results.csv`, so delete that file first to start again. To watch the birds learn, set `spectator = Spectator()` at the bottom of `train.py`.

To use a network you trained in the game, change `AI_FILE` in `main.py`.

## Project structure

| File | Contents |
|---|---|
| `main.py` | Game window, input and AI mode |
| `game.py`, `entities.py`, `settings.py` | Game rules, with no drawing code, so training can run without a window |
| `sprites.py`, `cave.py`, `screens.py` | Pixel art, the two looks and the menus |
| `network.py` | Neural network, crossover, mutation, saving and loading |
| `train.py`, `spectate.py` | Training loop and the window for watching it |
| `experiment.py`, `analyze.py`, `results.csv` | Hidden layer experiment, statistics and raw results |

Most code comments are in Croatian.

## Credits

Inspired by Flappy Bird by Dong Nguyen. This is a non-commercial learning project and isn't affiliated with the original. All graphics are drawn in code.
