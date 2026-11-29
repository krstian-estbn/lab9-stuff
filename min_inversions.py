from random import randrange

def random_number(a):
    return randrange(a)

def merge_sort(a, less):
    if len(a) <= 1:
        return a

    mid = len(a) // 2

    left = merge_sort(a[:mid], less)
    right = merge_sort(a[mid:], less)

    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if less(left[i], right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    result.extend(left[i:])
    result.extend(right[j:])

    return result


def find_bucket(x, pivots, less):
    left = -1
    right = len(pivots)

    while right - left > 1:
        mid = (left + right) // 2

        if less(x, pivots[mid]):
            right = mid
        else:
            left = mid

    return right

def minimize_inversion_count(is_card_less, swap_boxes, n=400, c=1632):
    m = 47
    k = 15

    positions = list(range(n))

    for i in range(m):
        j = i + random_number(n - i)
        positions[i], positions[j] = positions[j], positions[i]

    sample = merge_sort(positions[:m], is_card_less)


    ranks = []
    for i in range(k):
        ranks.append((i + 1) * m // (k + 1))

    pivots = []
    for r in ranks:
        pivots.append(sample[r])

    sample_bucket = [-1] * n
    is_pivot = [False] * n
    p = 0

    for rank in range(m):
        x = sample[rank]
        if p < k and rank == ranks[p]:
            is_pivot[x] = True
            p += 1
        else:
            sample_bucket[x] = p

    buckets = [[] for _ in range(k + 1)]
    for x in range(n):
        if is_pivot[x]:
            continue

        b = sample_bucket[x]

        if b == -1:
            b = find_bucket(x, pivots, is_card_less)

        buckets[b].append(x)

    for bucket in buckets:
        for i in range(len(bucket) - 1, 0, -1):
            j = random_number(i + 1)
            bucket[i], bucket[j] = bucket[j], bucket[i]


    order = []
    for b in range(k + 1):
        order.extend(buckets[b])
        if b < k:
            order.append(pivots[b])

    at = list(range(n))
    where = list(range(n))

    for i in range(n):
        card = order[i]
        j = where[card]

        if i != j:
            other = at[i]

            swap_boxes(i, j)

            at[i], at[j] = at[j], at[i]

            where[card] = i
            where[other] = j

    return None
