from collections import deque
from fractions import Fraction
from skating_lake import Answer

def compute_skating_probabilities(grid):
    r = len(grid)
    c = len(grid[0])
    n = r * c

    reverse = [[] for _ in range(n)]
    result = [-1] * n
    q = deque()

    dxy = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    directions = "UDLR"

    for i in range(r):
        for j in range(c):
            u = i * c + j
            d = directions.index(grid[i][j])
            
            dx, dy = dxy[d]
            ni = i + dx
            nj = j + dy

            if ni < 0:
                result[u] = 1       
                q.append(u)
            elif ni >= r:
                result[u] = 2       
                q.append(u)
            elif nj < 0:
                result[u] = 0    
                q.append(u)
            elif nj >= c:
                result[u] = 3    
                q.append(u)
            else:
                v = ni * c + nj
                reverse[v].append(u)

    while q:
        v = q.popleft()

        for u in reverse[v]:
            if result[u] == -1:
                result[u] = result[v]
                q.append(u)

    counts = [0] * 5
    for x in result:
        if x == -1:
            counts[4] += 1
        else:
            counts[x] += 1

    return Answer(
        exit_left=Fraction(counts[0], n),
        exit_top=Fraction(counts[1], n),
        exit_bottom=Fraction(counts[2], n),
        exit_right=Fraction(counts[3], n),
        loop_forever=Fraction(counts[4], n)
    )
