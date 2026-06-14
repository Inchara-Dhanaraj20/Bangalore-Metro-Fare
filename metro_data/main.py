import csv
from collections import defaultdict, deque

def load(file):
    stations = []
    with open(file, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            stations.append(row['station'])
    return stations
graph = defaultdict(list)
station_lines = defaultdict(set)

files = {
    "green": "green.csv",
    "pink": "pink.csv",
    "purple": "purple.csv",
    "yellow": "yellow.csv"
}

for line, file in files.items():
    stations = load(file)

    for i in range(len(stations)):
        station_lines[stations[i]].add(line)

        if i > 0:
            a = stations[i]
            b = stations[i-1]
            graph[a].append(b)
            graph[b].append(a)

def find_routes(start, end):
    routes = []
    queue = deque([[start]])

    while queue:
        path = queue.popleft()
        node = path[-1]

        if node == end:
            routes.append(path)
            continue

        for neighbor in graph[node]:
            if neighbor not in path:
                queue.append(path + [neighbor])

    return routes

def get_interchanges(route):
    interchanges = []
    for station in route:
        if len(station_lines[station]) > 1:
            interchanges.append(station)
    return interchanges

def fare(route):
    d = len(route) - 1
    if d <= 5:
        return 10
    elif d <= 10:
        return 20
    elif d <= 20:
        return 30
    else:
        return 40

start = input("Enter Source Station: ")
end = input("Enter Destination Station: ")

if start not in graph or end not in graph:
    print("Invalid station name")
else:
    routes = find_routes(start, end)

    if not routes:
        print("No route found")
    else:
        print("\nPossible Routes:\n")

        for i, r in enumerate(routes, 1):
            print(f"Route {i}:")
            print(" -> ".join(r))

            inter = get_interchanges(r)
            print("Interchanges:", ", ".join(inter) if inter else "None")

            print("Fare: ₹", fare(r))
            print("-" * 40)