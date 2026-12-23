GRAVITY = 0.5
JUMP_VELOCITY = -8
MAX_FALL_SPEED = 12   # ograničenje da ptica ne pada beskonačno brzo
BIRD_RADIUS = 20  # polumjer ptice
BIRD_X = 200      # ptica se vodoravno ne pomiče, cijevi idu prema njoj
START_Y = 300     # početna visina ptice, a i polazna visina za prvu cijev

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GROUND_Y = 580  # Y koordinata tla


PIPE_SPEED = 3        # koliko piksela se cijevi pomaknu ulijevo po tiku
PIPE_GAP = 130
PIPE_WIDTH = 70       # širina cijevi
PIPE_DISTANCE = 250  # udaljenost između cijevi
FIRST_PIPE_X = SCREEN_WIDTH - 100 # početna X koordinata prve cijevi
PIPE_MARGIN = 50   # najmanja visina cijevi koja mora ostati vidljiva gore i dolje
NEXT_PIPE_HEIGHT_RANGE = 200  # maksimalna razlika u visini između dvije susjedne cijevi

MIN_HEIGHT = PIPE_GAP // 2 + PIPE_MARGIN
MAX_HEIGHT = GROUND_Y - PIPE_GAP // 2 - PIPE_MARGIN
