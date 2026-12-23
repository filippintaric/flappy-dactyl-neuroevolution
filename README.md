# Flappy Dactyl

A Flappy Bird-style game in Python, and a small neural network that learned to play it through neuroevolution. The network, the training and the pixel art are written from scratch with NumPy and Pygame, without a machine learning library or image files.

**[Play it in your browser](https://filippintaricc-sketch.github.io/flappy-dactyl-neuroevolution/)**. The first load downloads about 14 MB, so it can take a little while.

![The trained network playing, first in the cave look and then in the bird look](docs/ai_playing.gif)

*The trained network playing. Halfway through, the theme button switches from the cave to the bird.*

## Run it on your computer

Tested with Python 3.9 on macOS. In the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

| Control | What it does |
|---|---|
| Space, click or tap | Flap |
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

Every generation gets new courses, so a network can't succeed by memorising one. The steps above describe `train.py`, which stops when a network passes 100 obstacles, or after 200 generations. The network in the game was trained with `train_best.py`, which scores each network by its average survival time over 12 courses instead of one.

## Experiment: does the hidden layer size affect learning speed?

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

## From lucky to reliable

A network that passes 100 obstacles once may just have had an easy course. My first network, `best_network.npz`, did that in training but crashed about once every 190 obstacles on new courses. Averaging fitness over 12 courses rewards networks that are reliable instead of lucky.

Both networks on the same 300 new courses, with games stopped at 1,000 obstacles:

| Network | Training courses per generation | Games without a crash | Median obstacles |
|---|---|---|---|
| `best_network.npz` | 1 | 2 of 300 | 136 |
| `ai_network.npz`, used in the game | 12 | **300 of 300** | 1,000 (the limit) |

The new network passed 300,000 obstacles without a crash. That isn't proof that it never crashes, but it suggests a rate below about 1 in 100,000.

I also trained six networks of each size this way and counted crashes in 300 new games:

| Hidden neurons | Crashes in each of the six trainings | Networks with no crashes |
|---|---|---|
| 3 | 0, 0, 0, 38, 46, 185 | 3 of 6 |
| 4 | 0, 0, 3, 9, 24, 30 | 2 of 6 |
| 5 | 0, 0, 0, 0, 1, 3 | 4 of 6 |
| 6 | 0, 0, 2, 29, 52, 58 | 2 of 6 |
| 7 | 0, 2, 9, 12, 30, 160 | 1 of 6 |
| 8 | 0, 0, 0, 2, 3, 9 | 3 of 6 |

Every size produced at least one network with no crashes, and six trainings per size are too few to rank them. Results varied a lot between trainings of the same size, so training several networks and keeping a reliable one is what counts. The game uses a network with 8 hidden neurons, a size I chose before this comparison.

The winner was picked on separate courses from the ones used for the final 300 games.

To make this fast enough, `fast_game.py` plays thousands of games at once with NumPy. `test_fast_game.py` checks that it gives exactly the same results as the normal game rules.

## Train your own

```bash
python train.py        # train each size in HIDDEN_SIZES and save the best networks
python experiment.py   # repeat the experiment: 240 runs, about 12 minutes on my laptop
python analyze.py      # print the statistics from results.csv
python train_best.py   # train the reliable network and compare sizes 3 to 8, about 5 minutes
python test_fast_game.py   # check that the fast game rules match the normal ones
```

`experiment.py` skips runs that are already in `results.csv`, so delete that file first to start again. To watch the birds learn, set `WATCH = True` at the top of `train.py`.

`train.py` saves its networks as `best_network_h3.npz` and so on. The game doesn't use them. `train_best.py` replaces `ai_network.npz`, the network used in the game. To play with a different one, change `AI_FILE` in `main.py`.

## Browser version

The same `main.py` runs on a web page with [pygbag](https://github.com/pygame-web/pygbag), which runs Python in the browser. To build it yourself:

```bash
pip install pygbag==0.9.3
python build_web.py
python -m http.server --directory build/web
```

Then open `http://127.0.0.1:8000`. It has to be this address: pygbag treats `localhost` as its own test server and won't load NumPy. GitHub publishes a new version after every push to `main`.

## Project structure

| File | Contents |
|---|---|
| `main.py` | Game window, input and AI mode |
| `game.py`, `entities.py`, `settings.py` | Game rules, with no drawing code, so training can run without a window |
| `build_web.py`, `.github/workflows/web.yml` | Building the browser version and publishing it |
| `sprites.py`, `cave.py`, `screens.py` | Pixel art, the two looks and the menus |
| `network.py` | Neural network, crossover, mutation, saving and loading |
| `train.py`, `spectate.py` | Training loop and the window for watching it |
| `experiment.py`, `analyze.py`, `results.csv` | Learning speed experiment, statistics and raw results |
| `train_best.py`, `reliability.csv` | Training for reliability, and the crash counts |
| `ai_network.npz`, `best_network.npz` | The network used in the game, and my first one for comparison |
| `fast_game.py`, `test_fast_game.py` | Game rules for many birds at once, and a test against `game.py` |

Most code comments are in Croatian.

## Credits

Inspired by Flappy Bird by Dong Nguyen. This is a non-commercial learning project and isn't affiliated with the original. All graphics are drawn in code.
