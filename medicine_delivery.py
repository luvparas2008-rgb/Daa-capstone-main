"""Smart medicine delivery: sorting, packing, routing and performance testing."""
import heapq
import random
import time
import csv
from pathlib import Path
from statistics import median
from itertools import combinations

ROOT = Path(__file__).resolve().parent

# (Order ID, Weight kg, Priority score, Deadline (hours), Destination)
ORDERS = [
    ('M1', 5, 14, 1, 'Clinic'),
    ('M2', 3, 7, 3, 'School'),
    ('M3', 4, 9, 2, 'Market'),
    ('M4', 2, 6, 2, 'Temple'),
    ('M5', 6, 15, 1, 'Hospital'),
    ('M6', 2, 4, 4, 'Library'),
    ('M7', 3, 8, 3, 'Station'),
]

CAPACITY = 12

EDGES = [('Pharmacy', 'Clinic', 3), ('Pharmacy', 'Market', 5),
         ('Clinic', 'Market', 2), ('Clinic', 'School', 6),
         ('Market', 'Temple', 4), ('School', 'Temple', 3),
         ('School', 'Hospital', 5), ('Temple', 'Hospital', 2),
         ('Temple', 'Library', 6), ('Hospital', 'Library', 3),
         ('Hospital', 'Station', 4), ('Library', 'Station', 2)]

NODES = ['Pharmacy', 'Clinic', 'Market', 'School', 'Temple',
         'Hospital', 'Library', 'Station']
HUB = 'Pharmacy'


def make_graph(nodes, edges):
    graph = {node: {} for node in nodes}
    for a, b, weight in edges:
        graph[a][b] = weight
        graph[b][a] = weight
    return graph


GRAPH = make_graph(NODES, EDGES)


def order_key(order):
    # earlier deadline first; if same deadline, higher priority first
    return order[3], -order[2]


def merge_sort(orders):
    if len(orders) <= 1:
        return orders[:]
    mid = len(orders) // 2
    left = merge_sort(orders[:mid])
    right = merge_sort(orders[mid:])
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if order_key(left[i]) <= order_key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    return result + left[i:] + right[j:]


def knapsack(orders, capacity):
    n = len(orders)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i, order in enumerate(orders, 1):
        weight, priority = order[1:3]
        for w in range(capacity + 1):
            dp[i][w] = dp[i-1][w]
            if weight <= w:
                dp[i][w] = max(dp[i][w], priority + dp[i-1][w-weight])
    selected = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i-1][w]:
            selected.append(orders[i-1])
            w -= orders[i-1][1]
    return selected[::-1], dp[n][capacity], dp


def dijkstra(graph, source):
    dist = {node: float('inf') for node in graph}
    parent = {source: None}
    dist[source] = 0
    queue = [(0, source)]
    while queue:
        d, node = heapq.heappop(queue)
        if d != dist[node]:
            continue
        for neighbor, weight in graph[node].items():
            new = d + weight
            if new < dist[neighbor]:
                dist[neighbor] = new
                parent[neighbor] = node
                heapq.heappush(queue, (new, neighbor))
    return dist, parent


def shortest_paths(graph, destinations, hub=HUB):
    return {node: dijkstra(graph, node) for node in sorted(set(destinations) | {hub})}


def nearest_neighbor(paths, destinations, hub=HUB):
    remaining = set(destinations) - {hub}
    route = [hub]
    total = 0
    while remaining:
        current = route[-1]
        next_stop = min(remaining, key=lambda x: (paths[current][0][x], x))
        total += paths[current][0][next_stop]
        route.append(next_stop)
        remaining.remove(next_stop)
    total += paths[route[-1]][0][hub]
    route.append(hub)
    return route, total


def expand_route(paths, route):
    walk = [route[0]]
    for a, b in zip(route, route[1:]):
        segment = [b]
        while segment[-1] != a:
            segment.append(paths[a][1][segment[-1]])
        walk.extend(segment[-2::-1])
    return walk


def display(orders):
    print(f"{'ID':<6}{'Weight':>8}{'Priority':>10}{'Deadline':>10}{'Destination':>14}")
    for oid, weight, priority, deadline, dest in orders:
        print(f'{oid:<6}{weight:>8}{priority:>10}{deadline:>10}{dest:>14}')


def demo():
    print('PHASE 1 | Original medicine orders')
    display(ORDERS)
    print('\nPHASE 2 | Sorted orders (deadline, then priority)')
    ordered = merge_sort(ORDERS)
    display(ordered)
    selected, value, dp = knapsack(ordered, CAPACITY)
    print(f'\nDP table (columns = capacity 0 through {CAPACITY})')
    print('Item ' + ' '.join(f'{w:>3}' for w in range(CAPACITY + 1)))
    for i, row in enumerate(dp):
        label = '-' if i == 0 else ordered[i-1][0]
        print(f'{label:<5}' + ' '.join(f'{v:>3}' for v in row))
    print('\nPHASE 3 | Packing plan')
    print('Selected orders:')
    display(selected)
    print(f'Vehicle capacity: {CAPACITY} kg')
    print('Total weight:', sum(p[1] for p in selected), 'kg')
    print('Maximum priority:', value)
    print('\nPHASE 4 | Dijkstra shortest distances from Pharmacy')
    destinations = {p[4] for p in selected}
    paths = shortest_paths(GRAPH, destinations)
    for node, distance in paths[HUB][0].items():
        print(f'{node}: {distance} km')
    route, total = nearest_neighbor(paths, destinations)
    walk = expand_route(paths, route)
    print('Delivery stops:', ' -> '.join(route))
    print('Actual road walk:', ' -> '.join(walk))
    print('Total route distance:', total, 'km')
    assert sum(p[1] for p in selected) <= CAPACITY
    assert sum(GRAPH[a][b] for a, b in zip(walk, walk[1:])) == total
    print('Sample correctness checks: PASS')


def generate_case(n, rng):
    nodes = [HUB] + [f'Z{i}' for i in range(1, max(5, n // 5))]
    edges = [(nodes[i], nodes[(i+1) % len(nodes)], rng.randint(1, 12)) for i in range(len(nodes))]
    for _ in range(2 * len(nodes)):
        a, b = rng.sample(nodes, 2)
        edges.append((a, b, rng.randint(1, 12)))
    orders = [(f'M{i+1}', rng.randint(1, 8), rng.randint(1, 25), rng.randint(1, 6),
               rng.choice(nodes[1:])) for i in range(n)]
    return orders, make_graph(nodes, edges), 2 * n


def measure(function, *args):
    times = []
    for _ in range(3):
        start = time.perf_counter()
        result = function(*args)
        times.append((time.perf_counter() - start) * 1000)
    return result, median(times)


def benchmark():
    rng = random.Random(7)
    rows = []
    print('PHASE 5 | Performance testing (median of 3 runs, ms)')
    print('Orders Nodes Capacity     Sort       DP  Dijkstra      TSP  Check')
    for n in [10, 50, 100, 200, 500]:
        orders, graph, cap = generate_case(n, rng)
        ordered, sort_ms = measure(merge_sort, orders)
        (selected, value, dp), dp_ms = measure(knapsack, ordered, cap)
        destinations = {p[4] for p in selected}
        paths, dij_ms = measure(shortest_paths, graph, destinations)
        (route, total), tsp_ms = measure(nearest_neighbor, paths, destinations)
        walk = expand_route(paths, route)
        assert ordered == sorted(orders, key=order_key)
        assert sum(p[1] for p in selected) <= cap
        assert sum(p[2] for p in selected) == value
        assert set(route[1:-1]) == destinations and route[0] == route[-1] == HUB
        assert sum(graph[a][b] for a, b in zip(walk, walk[1:])) == total
        if n == 10:
            best = max(sum(p[2] for p in subset) for k in range(n + 1)
                       for subset in combinations(orders, k) if sum(p[1] for p in subset) <= cap)
            assert best == value
        rows.append([n, len(graph), cap, sort_ms, dp_ms, dij_ms, tsp_ms, 'PASS'])
        print(f'{n:6} {len(graph):5} {cap:8} {sort_ms:8.4f} {dp_ms:8.4f} {dij_ms:9.4f} {tsp_ms:8.4f}  PASS')
    with open(ROOT / 'runtime_results.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Orders', 'Vertices', 'Capacity', 'Merge Sort ms', 'Knapsack ms',
                         'Dijkstra ms', 'TSP ms', 'Check'])
        writer.writerows(rows)
    try:
        import matplotlib.pyplot as plt
        styles = [(3, 'Merge Sort', 's'), (4, 'Knapsack (DP)', 'o'),
                  (5, 'Dijkstra (selected sources)', '^'), (6, 'Nearest Neighbor', 'D')]
        for index, label, marker in styles:
            plt.plot([r[0] for r in rows], [r[index] for r in rows],
                     marker=marker, linestyle='--', label=label)
        plt.yscale('log')
        plt.xlabel('Number of medicine orders')
        plt.ylabel('Median runtime (ms, log scale)')
        plt.title('Medicine delivery algorithm performance')
        plt.grid(True, alpha=.25)
        plt.legend()
        plt.tight_layout()
        plt.savefig(ROOT / 'runtime_comparison.png', dpi=180)
        plt.close()
        print('Runtime chart saved: runtime_comparison.png')
    except ImportError:
        print('Install matplotlib to generate the runtime chart.')
    print('All correctness checks passed.')


def main():
    while True:
        print('\nSMART MEDICINE DELIVERY SYSTEM')
        print('1. Display orders\n2. Sort orders\n3. Generate delivery plan\n4. Performance testing\n5. Exit')
        choice = input('Enter choice: ')
        if choice == '1':
            display(ORDERS)
        elif choice == '2':
            display(merge_sort(ORDERS))
        elif choice == '3':
            demo()
        elif choice == '4':
            benchmark()
        elif choice == '5':
            break
        else:
            print('Invalid choice.')


if __name__ == '__main__':
    main()
