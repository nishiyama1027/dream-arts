import sys

# 入力を読み取る
edges = {}       # (駅A, 駅B) -> 距離
stations = set() # 登場した駅の一覧

for line in sys.stdin:
    if line.strip() == "":
        continue
    a, b, d = line.split(",")
    a = int(a)
    b = int(b)
    d = float(d)
    stations.add(a)
    stations.add(b)
    if a == b:
        continue  # 自分に戻る路線は使えない
    key = tuple(sorted((a, b)))  # (1, 2) と (2, 1) を同じ扱いにする
    if key not in edges or d > edges[key]:
        edges[key] = d  # 同じ区間は一番長い距離だけ残す

# 駅ごとに行き先を並べた表の作成（距離の大きい順）
graph = {}
for s in stations:
    graph[s] = []
for (a, b), d in edges.items():
    graph[a].append((d, b))
    graph[b].append((d, a))
for s in stations:
    graph[s].sort(reverse=True)

# 各駅につながる一番長い路線の距離（枝刈りに使用）
max_edge = {}
for s in stations:
    if graph[s]:
        max_edge[s] = graph[s][0][0]
    else:
        max_edge[s] = 0
total_max = sum(max_edge.values())

best_route = []
best_distance = -1

# 貪欲法で仮の最長ルートを作成
# （各駅から出発して、未訪問の中で一番遠い駅へ進み続ける）
for start in stations:
    route = [start]
    visited = {start}
    distance = 0
    current = start
    while True:
        found = False
        for d, next_station in graph[current]:
            if next_station not in visited:
                visited.add(next_station)
                route.append(next_station)
                distance = distance + d
                current = next_station
                found = True
                break
        if not found:
            break
    if distance > best_distance:
        best_distance = distance
        best_route = route.copy()


def search(current, visited, route, distance, remaining):
    """current から先の行き方を全部試す。

    remaining は、未訪問の駅の max_edge の合計。
    distance + remaining が、これから伸ばせる距離の上限になる。
    """
    global best_route, best_distance
    if distance > best_distance:
        best_distance = distance
        best_route = route.copy()
    if distance + remaining <= best_distance:
        return  # 枝刈り：どう伸ばしても記録に届かない
    for d, next_station in graph[current]:
        if next_station not in visited:
            visited.add(next_station)
            route.append(next_station)
            search(next_station, visited, route,
                   distance + d, remaining - max_edge[next_station])
            route.pop()
            visited.remove(next_station)


# 全ての駅を出発点として試す
for s in stations:
    search(s, {s}, [s], 0, total_max - max_edge[s])

for s in best_route:
    sys.stdout.buffer.write((str(s) + "\r\n").encode())
