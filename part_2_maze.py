from pyamaze import maze, agent, COLOR
from collections import deque  
import random  

m = maze(20, 20)
m.CreateMaze(loopPercent=30)
start = (m.rows, m.cols) # start from bottom-right
goal = (1, 1)
max_battery = 30

charging_stations = []  
# get all cells by m.grid and convert to list so I can shuffle randomly.
all_cells = list(m.grid) 
random.shuffle(all_cells)

for i in range(6):
    charging_stations.append(all_cells[i])

print("Charging Stations:", charging_stations)  # to see there location


# BFS with Battery
def bfs(m, start, goal, max_battery):
    queue = deque()
    # queue stores: (current_cell, battery_left, path_taken)
    queue.append((start, max_battery, [start])) 


    best_battery = {}  # dictionary for pruning

    best_path = None 
    closest_cell = start 

    while queue: # run until queue is empty
        curr_cell, battery, path = queue.popleft() 

        # Manhattan distance: Check if current is closer to goal
        if abs(curr_cell[0] - goal[0]) + abs(curr_cell[1] - goal[1]) < \
           abs(closest_cell[0] - goal[0]) + abs(closest_cell[1] - goal[1]):
            closest_cell = curr_cell
            best_path = path

        if curr_cell == goal:
            print("SUCCESS")
            return path
        
        if battery == 0:
            continue 

        # pruning (We prune states if we have already reached the same cell with equal or higher battery, 
        # because the current path cannot lead to a better solution)
        if curr_cell in best_battery and best_battery[curr_cell] >= battery:
            continue # skip the path

        # store best battery for this cell
        best_battery[curr_cell] = battery

        # explore neighbors
        for d in 'ESNW':
            if m.maze_map[curr_cell][d] == True: 
                if d =='E': 
                    next_cell = (curr_cell[0], curr_cell[1] + 1)
                elif d == 'W':
                    next_cell = (curr_cell[0], curr_cell[1] - 1)
                elif d =='N':
                    next_cell = (curr_cell[0] - 1, curr_cell[1])
                elif d =='S':
                    next_cell = (curr_cell[0] + 1, curr_cell[1])

                new_battery = battery - 1 # each move costs 1 unit

                # Full recharge if charging station
                if next_cell in charging_stations:
                    new_battery = max_battery

                # update path
                queue.append((next_cell, new_battery, path + [next_cell]))

    # FAILED (No solution)
    print("FAILED")
    return best_path 



path = bfs(m, start,goal,max_battery)

a = agent(m, footprints=True, color=COLOR.cyan) # main agent
for c in charging_stations:
    agent(m, c[0], c[1], color=COLOR.green, filled=True)


# draw path
if path:
    path_dictionary = {}
    # convert list path to dictionary format for pyamaze
    for i in range(len(path) - 1):
        path_dictionary[path[i]] = path[i + 1]

    m.tracePath({a: path_dictionary}, delay=100) 

m.run()

