from heapq import heappop, heappush

def min_concert_dist(villages, roads):
    n = len(villages)

    if n == 1:
        return 0

    need = [v.l for v in villages]

    parols = [i for i in range(1, n - 1) if villages[i].p]
    m = len(parols)

    start_level = 1 if villages[0].p else 0

    graph = [[] for _ in range(n)]

    for eid, road in enumerate(roads):
        graph[road.x].append((road.y, eid))
        graph[road.y].append((road.x, eid))

    target_index = [-1] * n

    for i in range(m):
        target_index[parols[i]] = i

    target_index[n - 1] = m

    inf = 10**30


    edge_costs = [None] * (m + 1)
    def neighbors(state, road_costs):
        v, level = state

        for u, eid in graph[v]:
            if need[u] <= level:
                yield u, road_costs[eid]

    def dijkstra(source, level):
        level_index = level - start_level

        road_costs = edge_costs[level_index]

        if road_costs is None:
            denominator = level + 20

            road_costs = [
                (road.w + denominator - 1) // denominator + 1
                for road in roads
            ]

            edge_costs[level_index] = road_costs

        dist = [inf] * n
        answer = [inf] * (m + 1)

        remaining = 0

        for v in parols:
            if need[v] <= level:
                remaining += 1

        if need[n - 1] <= level:
            remaining += 1

        dist[source] = 0
        heap = [(0, source)]

        while heap and remaining > 0:
            d, v = heappop(heap)

            if d != dist[v]:
                continue

            index = target_index[v]

            if index != -1 and answer[index] == inf:
                answer[index] = d
                remaining -= 1

            for u, cost in neighbors((v, level), road_costs):
                nd = d + cost

                if nd < dist[u]:
                    dist[u] = nd
                    heappush(heap, (nd, u))

        return answer

    start_dist = dijkstra(0, start_level)
    best = start_dist[m]

    if m == 0:
        return None if best == inf else best

    limit = 1 << m
    full_mask = limit - 1

    dp = [[inf] * m for _ in range(limit)]

    for j in range(m):
        dp[1 << j][j] = start_dist[j]

    masks_by_size = [[] for _ in range(m + 1)]

    for mask in range(1, limit):
        bits = mask
        count = 0

        while bits:
            bits &= bits - 1
            count += 1

        masks_by_size[count].append(mask)

    for count in range(1, m + 1):
        level = start_level + count

        active = [False] * m

        for mask in masks_by_size[count]:
            bits = mask

            while bits:
                bit = bits & -bits
                i = bit.bit_length() - 1

                if dp[mask][i] < inf:
                    active[i] = True

                bits -= bit

        rows = [None] * m
        for i in range(m):
            if active[i] and need[parols[i]] <= level - 1:
                rows[i] = dijkstra(parols[i], level)

        for mask in masks_by_size[count]:
            bits = mask

            while bits:
                bit = bits & -bits
                i = bit.bit_length() - 1
                bits -= bit

                current = dp[mask][i]

                if current == inf:
                    continue

                row = rows[i]

                if row is None:
                    continue

                to_goal = row[m]

                if to_goal < inf and current + to_goal < best:
                    best = current + to_goal

                remaining = full_mask - mask

                while remaining:
                    next_bit = remaining & -remaining
                    j = next_bit.bit_length() - 1

                    travel = row[j]

                    if travel < inf:
                        next_mask = mask + next_bit
                        candidate = current + travel

                        if candidate < dp[next_mask][j]:
                            dp[next_mask][j] = candidate

                    remaining -= next_bit

    return None if best == inf else best
