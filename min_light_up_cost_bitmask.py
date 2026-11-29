from collections.abc import Sequence
from heapq import heappop, heappush
from array import array

type Grid = tuple[str, ...]
type Cell = tuple[int, int]
type Configuration = tuple[Grid, Cell]


def grid_to_mask(grid, cols):
    mask = 0

    for i in range(len(grid)):
        for j in range(cols):
            if grid[i][j] == 'O':
                mask |= 1 << (i * cols + j)

    return mask


def change_cells(mask, cells_mask, command):
    if command == 'P':
        return mask ^ cells_mask
    elif command == '1':
        return mask | cells_mask
    else:
        return mask & ~cells_mask


def neighbors(state, n, moves, cross_masks, cross_costs, square_masks, light_costs, off_costs):
    mask, pos = divmod(state, n)

    for next_pos, edge_cost, action in moves[pos]:
        yield mask * n + next_pos, edge_cost, action

    new_mask = change_cells(mask, cross_masks[pos], 'P')
    yield new_mask * n + pos, cross_costs[pos], ord('P')

    square = square_masks[pos]

    if square:
        new_mask = change_cells(mask, square, '1')
        if new_mask != mask:
            yield new_mask * n + pos, light_costs[pos], ord('1')

        new_mask = change_cells(mask, square, '0')
        if new_mask != mask:
            yield new_mask * n + pos, off_costs[pos], ord('0')


def dijkstra(start, goal, get_neighbors, state_count):
    infinity = 10**18
    dist = array('q', [infinity]) * state_count
    parent = array('i', [-1]) * state_count
    action = bytearray(state_count)

    dist[start] = 0
    heap = [start]

    while heap:
        entry = heappop(heap)
        cost, state = divmod(entry, state_count)

        if cost != dist[state]:
            continue

        if state == goal:
            break

        for next_state, edge_cost, command in get_neighbors(state):
            new_cost = cost + edge_cost

            if new_cost < dist[next_state]:
                dist[next_state] = new_cost
                parent[next_state] = state
                action[next_state] = command

                heappush(heap, new_cost * state_count + next_state)

    return dist, parent, action


def min_light_up_cost(start: Configuration, target: Configuration, w: Sequence[Sequence[int]], m: int, f: int, l: int, o: int) -> tuple[int, str] | None:
    source_grid, source_cursor = start
    target_grid, target_cursor = target

    rows = len(source_grid)
    cols = len(source_grid[0])
    n = rows * cols

    source_mask = grid_to_mask(source_grid, cols)
    target_mask = grid_to_mask(target_grid, cols)

    source_pos = source_cursor[0] * cols + source_cursor[1]
    target_pos = target_cursor[0] * cols + target_cursor[1]

    source = source_mask * n + source_pos
    goal = target_mask * n + target_pos

    if source == goal:
        return 0, ""

    weights = [w[i][j] for i in range(rows) for j in range(cols)]

    moves = [[] for _ in range(n)]

    cross_masks = [0] * n
    cross_costs = [0] * n

    square_masks = [0] * n
    light_costs = [0] * n
    off_costs = [0] * n

    for pos in range(n):
        row, col = divmod(pos, cols)

        if row > 0:
            q = pos - cols
            moves[pos].append((q, m + weights[q], ord('U')))

        if row + 1 < rows:
            q = pos + cols
            moves[pos].append((q, m + weights[q], ord('D')))

        if col > 0:
            q = pos - 1
            moves[pos].append((q, m + weights[q], ord('L')))

        if col + 1 < cols:
            q = pos + 1
            moves[pos].append((q, m + weights[q], ord('R')))

        cross_mask = 1 << pos
        total = weights[pos]

        if row > 0:
            q = pos - cols
            cross_mask |= 1 << q
            total += weights[q]

        if row + 1 < rows:
            q = pos + cols
            cross_mask |= 1 << q
            total += weights[q]

        if col > 0:
            q = pos - 1
            cross_mask |= 1 << q
            total += weights[q]

        if col + 1 < cols:
            q = pos + 1
            cross_mask |= 1 << q
            total += weights[q]

        cross_masks[pos] = cross_mask
        cross_costs[pos] = f + total

        if row + 1 < rows and col + 1 < cols:
            q1 = pos
            q2 = pos + 1
            q3 = pos + cols
            q4 = pos + cols + 1

            square_masks[pos] = ((1 << q1) | (1 << q2) | (1 << q3) | (1 << q4))
            total = (weights[q1] + weights[q2] + weights[q3] + weights[q4])

            light_costs[pos] = l + total
            off_costs[pos] = o + total
    state_count = n * (1 << n)

    def get_neighbors(state):
        return neighbors(state, n, moves, cross_masks, cross_costs, square_masks, light_costs, off_costs)

    dist, parent, action = dijkstra(source, goal, get_neighbors, state_count)
    infinity = 10**18
    if dist[goal] == infinity:
        return None

    answer = bytearray()
    state = goal
    while state != source:
        answer.append(action[state])
        state = parent[state]

    answer.reverse()

    return dist[goal], bytes(answer).decode()
