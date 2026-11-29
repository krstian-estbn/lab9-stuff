from collections.abc import Sequence
from heapq import heappop, heappush

# this was my code sa lab mismo kaso inayos ko
type Grid = tuple[str, ...]
type Cell = tuple[int, int]
type Configuration = tuple[Grid, Cell]


def change_cells(grid, cells, command, w):
    new_grid = [list(row) for row in grid]
    cost = 0

    for i, j in cells:
        if command == 'P':
            if new_grid[i][j] == '.':
                new_grid[i][j] = 'O'
            else:
                new_grid[i][j] = '.'

        elif command == '1':
            new_grid[i][j] = 'O'

        else:
            new_grid[i][j] = '.'

        cost += w[i][j]

    return tuple(''.join(row) for row in new_grid), cost

def neighbors(state, w, m, f, l, o):
    grid, row, col = state
    rows = len(grid)
    cols = len(grid[0])

    result = []
    if row > 0:
        result.append(((grid, row - 1, col), m + w[row - 1][col], 'U'))

    if row + 1 < rows:
        result.append(((grid, row + 1, col), m + w[row + 1][col], 'D'))

    if col > 0:
        result.append(((grid, row, col - 1), m + w[row][col - 1], 'L'))

    if col + 1 < cols:
        result.append(((grid, row, col + 1), m + w[row][col + 1], 'R'))


    cells = [(row, col)]
    if row > 0:
        cells.append((row - 1, col))
    if row + 1 < rows:
        cells.append((row + 1, col))
    if col > 0:
        cells.append((row, col - 1))
    if col + 1 < cols:
        cells.append((row, col + 1))
    new_grid, flip_cost = change_cells(grid, cells, 'P', w)

    result.append(((new_grid, row, col), f + flip_cost, 'P'))


    if row + 1 < rows and col + 1 < cols:
        cells = [(row, col), (row, col + 1), (row + 1, col), (row + 1, col + 1)]
        
        new_grid, light_cost = change_cells(grid, cells, '1', w)
        result.append(((new_grid, row, col), l + light_cost, '1'))

        new_grid, off_cost = change_cells(grid, cells, '0', w)
        result.append(((new_grid, row, col), o + off_cost, '0'))
    return result


def dijkstra(start, goal, get_neighbors):
    dist = {start: 0}
    parent = {}
    heap = [(0, start)]

    while heap:
        cost, state = heappop(heap)

        if cost != dist[state]:
            continue

        if state == goal:
            break

        for next_state, edge_cost, action in get_neighbors(state):
            new_cost = cost + edge_cost

            if new_cost < dist.get(next_state, float('inf')):
                dist[next_state] = new_cost
                parent[next_state] = (state, action)

                heappush(heap, (new_cost, next_state))

    return dist, parent


def min_light_up_cost(start: Configuration, target: Configuration, w: Sequence[Sequence[int]], m: int, f: int, l: int, o: int) -> tuple[int, str] | None:
    source_grid, source_cursor = start
    target_grid, target_cursor = target

    source = (source_grid, source_cursor[0], source_cursor[1])
    goal = (target_grid, target_cursor[0], target_cursor[1])


    def get_neighbors(state):
        return neighbors(state, w, m, f, l, o)

    dist, parent = dijkstra(source, goal, get_neighbors)
    if goal not in dist:
        return None


    answer = []
    state = goal

    while state != source:
        previous, action = parent[state]
        answer.append(action)
        state = previous

    answer.reverse()

    return dist[goal], ''.join(answer)
