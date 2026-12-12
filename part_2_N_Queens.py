import pygame
import random
import math

pygame.init()
screen = pygame.display.set_mode((900, 650))
pygame.display.set_caption("N-Queens Solver")


LIGHT_SQ = (240, 217, 181)
DARK_SQ  = (181, 136, 99)

font_big   = pygame.font.Font(None, 48)
font_mid   = pygame.font.Font(None, 34)
font_small = pygame.font.Font(None, 26)

# Game variables
N = 8
board = [random.randint(0, N-1) for _ in range(N)]
# Each index is a column, each value is a row

selected_algo = "Steepest"  
status = "Ready"  

# Animation variables
solving = False  
solution_steps = []  # list of boards, Every time a queen moves, we save a snapshot. 

step_index = 0  # which snapshot we are currently showing
last_step_time = 0  
STEP_DELAY = 150  # controls speed

clock = pygame.time.Clock()



# Heuristic (number of attakes)
def attacks(board):
    h = 0  
    for c1 in range(len(board)):
        for c2 in range(c1 + 1, len(board)):
            r1, r2 = board[c1], board[c2]
            if r1 == r2 or abs(r1 - r2) == abs(c1 - c2):
                h += 1
    return h


# Category A: Steepest-Ascent Hill Climbing
def steepest_ascent(board):
    b = board[:] # make a copy so we don't modify the original
    steps = [b[:]]  # start the snapshots list with the current board 
    current_h = attacks(b)

    while True:
        best_move = None
        best_h = current_h

        # Steepest part: tries every possible move for every queen. 
        for c in range(N):
            orig_r = b[c]
            for r in range(N):
                if r == orig_r:
                    continue
                # Make a temporary board and calculate its attacks:
                temp = b[:] 
                temp[c] = r
                temp_h = attacks(temp)
                if temp_h < best_h:
                    best_h = temp_h
                    best_move = (c, r)

        # If after checking everything no move was better: we're stuck 
        # Break out of the loop (local or global minimum).
        if best_move is None:
            break

        # Save a snapshot:
        c, r = best_move
        b[c] = r
        current_h = best_h
        steps.append(b[:])

        # check if solved
        if current_h == 0:
            break

    return steps


# Category B: Simulated Annealing
def simulated_annealing(board):
    b = board[:]
    current_h = attacks(b)
    T = 100.0  # starting temperature, high so we accept bad moves early
    cooling_rate = 0.985 # each iteration T gets multiplied by this, so it slowly drops
    steps = [b[:]]

    for _ in range(8000): 
        # Stop early if solved or if temperature is basically zero
        if current_h == 0:
            break
        if T < 0.01:
            break

        # Pick a random queen c and a random new r.
        # If the queen is already there, skip this iteration but still cool down.
        c = random.randint(0, N - 1)
        r = random.randint(0, N - 1)
        if b[c] == r:
            T *= cooling_rate
            continue

        temp = b[:]
        temp[c] = r
        temp_h = attacks(temp)

        # new board is better:
        if temp_h <= current_h:
            b = temp
            current_h = temp_h
            steps.append(b[:])

        # new board is worse:
        else:
            p = math.exp(-(temp_h - current_h) /T) # calculate probability
            # Roll a random number, if less than p: accept anyway
            if random.random() < p: 
                b = temp
                current_h = temp_h
                steps.append(b[:])
                # This is what allows SA to escape local minima. 
                # At high T, p is high so we accept bad moves often. 
                # At low T, p is tiny so we rarely accept bad moves.

        T *= cooling_rate # Cool down the temperature after every iteration

    return steps


# Category C: CSP Backtracking with Forward Checking
def csp_backtracking(n):
    steps = []
    board_snap = [-1] *n # all columns empty at start (-1: no queen)

    # a dictionary where domains[col] is a list of rows still available for that column. 
    # Starts as all rows possible for every column.
    domains = {c: list(range(n)) for c in range(n)}

    # Checks if placing a queen at (col,row) conflicts with any placed queen
    def is_safe(col, row, assignment):
        for c, r in assignment.items():
            if r == row or abs(r - row) == abs(c - col):
                return False
        return True


    # Forward Checking: after placing a queen at (col, row), 
    # it goes through every unassigned column and removes rows that would now conflict:
    def forward_check(domains, col, row, assignment):
        new_domains = {c: list(v) for c, v in domains.items()}
        for c in range(n):
            if c in assignment:
                continue

            to_remove = [] 
            # check for attacks in new rows and remove unvalid rows
            for r in new_domains[c]:
                if r == row or abs(r - row) == abs(c - col):
                    to_remove.append(r)

            for r in to_remove:
                new_domains[c].remove(r)
                 
            if len(new_domains[c]) == 0:
                return None
        return new_domains


    def backtrack(col, assignment, domains):
        # Base case: 
        # if we placed queens in all N columns: success.
        if col == n:
            return True

        # Try each available row for this column. 
        for row in domains[col]:
            # If safe, place the queen, save a snapshot:
            if is_safe(col, row, assignment):
                assignment[col] = row
                board_snap[col] = row
                steps.append(board_snap[:])

                # Run forward checking. 
                # If it didn't hit a dead end, try the next column recursively.
                new_domains = forward_check(domains, col, row, assignment)
                if new_domains is not None:
                    if backtrack(col + 1, assignment, new_domains):
                        return True

                # Backtrack — undo the placement, 
                # save a snapshot showing the queen removed, 
                del assignment[col]
                board_snap[col] = -1  # try the next row.
                steps.append(board_snap[:])

        return False

    backtrack(0, {}, domains) # Start from column 0 with empty assignment.
    return steps


# Draw the board and queens
def draw_board(board):
    # Board is always 480px wide
    cell = 480 //N 
    #  top-left corner of the board on screen:
    bx = 30
    by = 120

    # If (col + row) is even: light color, odd: dark color
    for col in range(N):
        for row in range(N):
            color = LIGHT_SQ if (col + row) % 2 == 0 else DARK_SQ
            pygame.draw.rect(screen, color, (bx + col * cell, by + row * cell, cell, cell))

    # For each queen:
    for col in range(N):
        r = board[col]
        if r < 0:  # skip if -1 (empty)
            continue
        # Calculate the center pixel:
        cx = bx + col * cell + cell// 2
        cy = by + r * cell + cell //2
        radius = cell//2 - 5
        
        pygame.draw.circle(screen, (200,0,0), (cx, cy), radius)
    pygame.draw.rect(screen, (255,255, 255), (bx, by, N *cell, N * cell), 2)


# Draw a button and return if it was hovered
def draw_button(text,x, y,w, h, active=False, hover=False):
    if active:
        color = (0, 150,136)
    elif hover:  
        color = (100,100, 100)
    else:
        color = (60,60,60) 

    pygame.draw.rect(screen, color, (x,y,w,h), border_radius=5)
    pygame.draw.rect(screen, (255,255,255), (x, y, w, h), 1, border_radius=5)
    txt = font_small.render(text, True, (255, 255, 255))
    screen.blit(txt, (x+w // 2 - txt.get_width() //2, y + h //2 - txt.get_height() //2))


# Returns True if the mouse position is inside the rectangle
def clicked(pos, x,y,w, h):
    return x <= pos[0] <= x+ w and y <= pos[1] <= y+h


# Main loop
running = True

while running:
    screen.fill((40, 40,40))
    mouse = pygame.mouse.get_pos() # for hover effects

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = event.pos

            # N selector
            if clicked(pos, 530,130,60, 30):
                N = 4
                board = [random.randint(0, N-1) for _ in range(N)]
                solution_steps = []
                step_index = 0
                status = "Ready"
                solving = False

            if clicked(pos,600,130, 60, 30):
                N = 8
                board = [random.randint(0, N-1) for _ in range(N)]
                solution_steps = []
                step_index = 0
                status = "Ready"
                solving = False
            if clicked(pos, 670, 130,65, 30):
                N = 12
                board = [random.randint(0, N-1) for _ in range(N)]
                solution_steps = []
                step_index = 0
                status = "Ready"
                solving = False


            # Algorithm selector
            if clicked(pos, 530,180,120, 30):
                selected_algo = "Steepest"
                status = "Steepest HC selected"
            if clicked(pos, 640,180,130,30):
                selected_algo = "SimAnn"
                status = "Sim. Annealing selected"
            if clicked(pos, 530,220,260,30):
                selected_algo = "CSP"
                status = "CSP selected"

            # Randomize button
            if clicked(pos, 530, 290, 100, 35):
                board = [random.randint(0, N-1) for _ in range(N)]
                solution_steps = []
                step_index = 0
                status = "Randomized!"
                solving = False
            # Reset button
            if clicked(pos, 640, 290, 100, 35):
                board = [random.randint(0, N-1) for _ in range(N)]
                solution_steps = []
                step_index = 0
                status = "Ready"
                solving = False

            # Clear button (useful for CSP so board starts empty)
            if clicked(pos, 530,340, 100, 35):
                board = [-1] * N
                solution_steps = []
                step_index = 0
                status = "Board cleared"
                solving = False

            # Start button
            if clicked(pos, 640,340, 100, 35):
                if not solving:
                    if selected_algo == "Steepest":
                        b = [r if r >= 0 else random.randint(0, N-1) for r in board]
                        solution_steps = steepest_ascent(b)
                    elif selected_algo == "SimAnn":
                        b = [r if r >= 0 else random.randint(0, N-1) for r in board]
                        solution_steps = simulated_annealing(b)
                    else:
                        solution_steps = csp_backtracking(N)

                    if solution_steps:
                        step_index = 0
                        last_step_time = pygame.time.get_ticks()
                        solving = True
                        status = "Solving..."

            # Click on board to place/remove queen
            cell = 480 //N
            bx, by = 30, 120
            if not solving:
                if bx <= pos[0] <= bx + N * cell and by <= pos[1] <= by + N * cell:
                    col = (pos[0] - bx) // cell
                    row = (pos[1] - by) // cell
                    if 0 <= col < N and 0 <= row < N:
                        if board[col] == row:
                            board[col] = -1
                        else:
                            board[col] = row
                        solution_steps = []
                        step_index = 0

    # Animation: show next step
    if solving and solution_steps:
        now = pygame.time.get_ticks()
        if now - last_step_time >= STEP_DELAY:
            last_step_time = now
            board = solution_steps[step_index][:]
            step_index += 1

            if step_index >= len(solution_steps):
                solving = False
                h = attacks([r for r in board if r >= 0])
                if h == 0:
                    status = "Solution Found!"
                else:
                    status = "Stuck in Local Minimum!"
                step_index = len(solution_steps) - 1

    # Draw board
    draw_board(board)

    # Title
    title = font_big.render("N-Queens Solver", True, (255,255,255))
    screen.blit(title, (30, 20))



    # Attacks counter
    h_val = attacks([r for r in board if r >= 0])
    h_color = (255, 215, 0) 
    h_text = font_mid.render(f"Attacks (h) = {h_val}", True, h_color)
    screen.blit(h_text, (30, 70))

    # Status
    s_color = (0,200, 0) if "Found" in status else (200, 0, 0) if "Stuck" in status else (255,255,255)
    s_text = font_mid.render(f"Status: {status}", True, s_color)
    screen.blit(s_text, (30, 625))




    # Right panel labels and buttons
    screen.blit(font_small.render("Board Size:", True, (200, 200, 200)), (530, 110))
    draw_button("N=4",  530, 130, 60, 30, active=(N == 4),  hover=clicked(mouse, 530, 130, 60, 30))
    draw_button("N=8",  600, 130, 60, 30, active=(N == 8),  hover=clicked(mouse, 600, 130, 60, 30))
    draw_button("N=12", 670, 130, 65, 30, active=(N == 12), hover=clicked(mouse, 670, 130, 65, 30))

    screen.blit(font_small.render("Algorithm:", True, (200, 200, 200)), (530, 165))
    draw_button("Steepest HC",    530, 180, 120, 30, active=(selected_algo == "Steepest"), hover=clicked(mouse, 530, 180, 100, 30))
    draw_button("Sim. Annealing", 660, 180, 130, 30, active=(selected_algo == "SimAnn"),   hover=clicked(mouse, 640, 180, 100, 30))
    draw_button("CSP / BT + FC",  530, 225, 200, 30, active=(selected_algo == "CSP"),      hover=clicked(mouse, 530, 220, 210, 30))

    screen.blit(font_small.render("Controls:", True, (200, 200, 200)), (530, 272))
    draw_button("Randomize", 530, 290, 100, 35, hover=clicked(mouse, 530, 290, 100, 35))
    draw_button("Reset",     640, 290, 100, 35, hover=clicked(mouse, 640, 290, 100, 35))
    draw_button("Clear",     530, 340, 100, 35, hover=clicked(mouse, 530, 340, 100, 35))
    draw_button("Start",     640, 340, 100, 35, hover=clicked(mouse, 640, 340, 100, 35))

    pygame.display.update()
    clock.tick(60)

pygame.quit()

