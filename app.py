from flask import Flask, render_template, request
import csv, os
from collections import defaultdict, deque

app = Flask(__name__)
DATA_DIR = "metro_data"

INTERCHANGE_ALIASES = {
    "Nadaprabhu Kempegowda Station (Majestic)": [
        "Nadaprabhu Kempegowda Station (Majestic) (Interchange with Purple Line)",
        "Nadaprabhu Kempegowda Station (Majestic)",
    ],
    "Rashtreeya Vidyalaya Road": [
        "Rashtreeya Vidyalaya Road (Interchange with Yellow Line)",
        "Rashtreeya Vidyalaya Road (RV Road)",
    ],
    "Jayadeva Hospital": [
        "Jayadeva Hospital (Interchange ? Yellow Line)",
        "Jayadeva Hospital",
    ],
    "Mahatma Gandhi Road": [
        "Mahatma Gandhi Road (Interchange ? Purple Line)",
        "Mahatma Gandhi Road",
    ],
    "Nagawara": ["Nagawara (Interchange ? Blue Line)"],
}

alias_to_canonical = {
    alias: canonical
    for canonical, aliases in INTERCHANGE_ALIASES.items()
    for alias in aliases
}
alias_to_canonical.update({c: c for c in INTERCHANGE_ALIASES})


def normalize(name):
    return alias_to_canonical.get(name.strip(), name.strip())


def parse_csv(filename):
    with open(os.path.join(DATA_DIR, filename), newline='', encoding='utf-8') as f:
        rows = list(csv.reader(f))

    hi = next((i for i, r in enumerate(rows) if len(r) > 2 and r[2].strip() == "STATION NAMES"), None)
    if hi is None:
        return [], {}

    headers = [h.strip() for h in rows[hi][3:] if h.strip()]
    stations, fare_matrix = [], {}

    for row in rows[hi + 1:]:
        src = row[2].strip() if len(row) > 2 else ""
        if not src:
            continue
        stations.append(src)
        for j, dst in enumerate(headers):
            val = row[3 + j].strip() if (3 + j) < len(row) else ""
            if val and val != "X":
                try:
                    fare_matrix[(src, dst)] = int(val)
                except ValueError:
                    pass

    return stations, fare_matrix


LINE_FILES = {"Green": "green.csv", "Pink": "pink.csv", "Purple": "purple.csv", "Yellow": "yellow.csv"}
LINE_COLORS = {"Green": "#2e7d32", "Pink": "#e91e8c", "Purple": "#6a1b9a", "Yellow": "#f9a825"}

line_fare_matrices = {}
station_lines = defaultdict(set)
all_stations_set = set()
line_station_order = {}


def build_data():
    for line, filename in LINE_FILES.items():
        stations, fare_matrix = parse_csv(filename)
        line_fare_matrices[line] = fare_matrix
        canon = [(normalize(s), s) for s in stations]
        line_station_order[line] = canon
        for c, s in canon:
            station_lines[c].add(line)
            all_stations_set.add(c)


build_data()
ALL_STATIONS = sorted(all_stations_set)
INTERCHANGE_NODES = {s for s, ls in station_lines.items() if len(ls) > 1}


def get_fare(line, raw_src, raw_dst):
    m = line_fare_matrices.get(line, {})
    return m.get((raw_src, raw_dst), m.get((raw_dst, raw_src), 0))


def get_stops_between(line, from_canon, to_canon):
    order = line_station_order.get(line, [])
    canon_list = [c for c, _ in order]
    if from_canon not in canon_list or to_canon not in canon_list:
        return []
    a, b = canon_list.index(from_canon), canon_list.index(to_canon)
    if a > b:
        a, b = b, a
        return list(reversed(order[a:b + 1]))
    return order[a:b + 1]


def build_full_route(segments):
    full_stops = []
    total_fare = 0

    for from_c, to_c, line in segments:
        stops = get_stops_between(line, from_c, to_c)
        if not stops:
            continue
        total_fare += get_fare(line, stops[0][1], stops[-1][1])
        for idx, (canon, raw) in enumerate(stops):
            if idx == 0 and full_stops:
                continue
            full_stops.append({"name": canon, "line": line, "color": LINE_COLORS[line]})

    return full_stops, min(total_fare, 90)


def build_seg_graph(start, end):
    waypoints = INTERCHANGE_NODES | {start, end}
    seg_graph = defaultdict(list)

    for line, order in line_station_order.items():
        canon_list = [c for c, _ in order]
        wps_on_line = [c for c in canon_list if c in waypoints]

        # Connect every pair of waypoints on this line — not just adjacent ones.
        # This allows e.g. Silk Institute → Majestic directly on Green line
        # even when RV Road (another interchange) lies between them.
        for i in range(len(wps_on_line)):
            for j in range(i + 1, len(wps_on_line)):
                a, b = wps_on_line[i], wps_on_line[j]
                if (b, line) not in seg_graph[a]:
                    seg_graph[a].append((b, line))
                if (a, line) not in seg_graph[b]:
                    seg_graph[b].append((a, line))

    return seg_graph


def find_all_routes(start, end):
    if start == end:
        return []

    seg_graph = build_seg_graph(start, end)

    queue = deque([(start, [])])
    results = []
    seen_keys = set()
    min_hops = None

    while queue:
        current, segments = queue.popleft()

        if min_hops is not None and len(segments) > min_hops + 2:
            break

        if current == end:
            full_stops, fare = build_full_route(segments)
            # Deduplicate by exact stop list
            key = tuple(s["name"] for s in full_stops)
            if key not in seen_keys:
                seen_keys.add(key)
                results.append((segments, full_stops, fare))
            if min_hops is None:
                min_hops = len(segments)
            continue

        visited = {s[0] for s in segments} | {start}
        for neighbor, line in seg_graph[current]:
            if neighbor not in visited:
                queue.append((neighbor, segments + [(current, neighbor, line)]))

    return results


def route_lines(segments):
    seen, lines = [], []
    for _, _, line in segments:
        if not seen or seen[-1] != line:
            seen.append(line)
            lines.append(line)
    return lines


def get_interchanges(segments):
    return [segments[i][0] for i in range(1, len(segments))]


@app.route('/')
def index():
    return render_template("index.html", stations=ALL_STATIONS)


@app.route('/find', methods=['POST'])
def find():
    source = normalize(request.form.get('source', ''))
    destination = normalize(request.form.get('destination', ''))

    if not source or not destination:
        return render_template("index.html", stations=ALL_STATIONS, error="Please select both stations.")
    if source == destination:
        return render_template("index.html", stations=ALL_STATIONS, error="Source and destination are the same.")

    routes = find_all_routes(source, destination)

    if not routes:
        return render_template("index.html", stations=ALL_STATIONS,
                               error="No route found.", source=source, destination=destination)

    results = []
    for segments, full_stops, fare in routes:
        results.append({
            "stops": full_stops,
            "stop_count": len(full_stops) - 1,
            "fare": fare,
            "lines": route_lines(segments),
            "interchanges": get_interchanges(segments),
        })

    results.sort(key=lambda r: (r["stop_count"], r["fare"]))

    return render_template("index.html", stations=ALL_STATIONS, results=results,
                           source=source, destination=destination, line_colors=LINE_COLORS)


if __name__ == "__main__":
    app.run(debug=True)
