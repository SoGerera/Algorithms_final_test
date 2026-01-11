import heapq
from collections import defaultdict


def read_input(filename="input.txt"):
    with open(filename, 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f]

    cities = {}
    roads = []
    requests = []
    section = None

    for line in lines:
        if not line:
            continue

        if line == "[CITIES]":
            section = "CITIES"
            continue
        elif line == "[ROADS]":
            section = "ROADS"
            continue
        elif line == "[REQUESTS]":
            section = "REQUESTS"
            continue

        if section == "CITIES":
            parts = line.split(':')
            if len(parts) == 2:
                city_id = int(parts[0].strip())
                city_name = parts[1].strip()
                cities[city_id] = city_name

        elif section == "ROADS":
            if ':' not in line:
                continue
            nodes_part, costs_part = line.split(':', 1)
            node1, node2 = map(int, nodes_part.strip().split('-'))
            length, time, cost = map(int, costs_part.strip().split(','))
            roads.append((node1, node2, length, time, cost))

        elif section == "REQUESTS":
            if '|' not in line:
                continue
            route_part, priority_part = line.split('|', 1)
            start_city, end_city = route_part.strip().split('->')
            start_city = start_city.strip()
            end_city = end_city.strip()

            priorities = priority_part.strip()
            if priorities.startswith('{') and priorities.endswith('}'):
                priorities = priorities[1:-1].split(',')
                priorities = [p.strip() for p in priorities]
            else:
                priorities = []

            requests.append((start_city, end_city, priorities))

    return cities, roads, requests


def build_graph(roads):
    graph = defaultdict(list)
    for node1, node2, length, time, cost in roads:
        graph[node1].append((node2, length, time, cost))
        graph[node2].append((node1, length, time, cost))
    return graph


def dijkstra(graph, start, target, criterion):
    if start not in graph or target not in graph:
        return None, (float('inf'), float('inf'), float('inf'))

    idx = {"Д": 0, "В": 1, "С": 2}[criterion]

    distances = {node: float('inf') for node in graph}
    distances[start] = 0

    metrics = {start: (0, 0, 0)}

    previous = {start: None}
    pq = [(0, start)]

    while pq:
        current_dist, current_node = heapq.heappop(pq)

        if current_node == target:
            break

        if current_dist > distances[current_node]:
            continue

        for neighbor, length, time, cost in graph[current_node]:
            curr_len, curr_time, curr_cost = metrics[current_node]

            new_len = curr_len + length
            new_time = curr_time + time
            new_cost = curr_cost + cost
            new_metrics = (new_len, new_time, new_cost)

            new_dist = new_metrics[idx]

            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                metrics[neighbor] = new_metrics
                previous[neighbor] = current_node
                heapq.heappush(pq, (new_dist, neighbor))

    if target not in previous:
        return None, (float('inf'), float('inf'), float('inf'))

    path = []
    current = target
    while current is not None:
        path.append(current)
        current = previous[current]
    path.reverse()

    return path, metrics[target]


def find_compromise_path(graph, start, target, priorities):
    if start not in graph or target not in graph:
        return None, (float('inf'), float('inf'), float('inf'))

    all_paths = {}
    for criterion in ["Д", "В", "С"]:
        path, metrics = dijkstra(graph, start, target, criterion)
        if path is not None:
            all_paths[criterion] = (path, metrics)

    if not all_paths:
        return None, (float('inf'), float('inf'), float('inf'))

    available_paths = []
    for priority in priorities:
        if priority in all_paths:
            available_paths.append(all_paths[priority])

    if not available_paths:
        first_key = list(all_paths.keys())[0]
        return all_paths[first_key]

    priority_order = {"Д": 0, "В": 1, "С": 2}
    order_indices = [priority_order[p] for p in priorities]

    best_path = min(
        available_paths,
        key=lambda x: tuple(x[1][i] for i in order_indices)
    )

    return best_path


def main():
    """Основная функция"""
    cities, roads, requests = read_input("input.txt")

    if not cities:
        print("Ошибка: не найдены города в input.txt")
        return

    if not roads:
        print("Ошибка: не найдены дороги в input.txt")
        return

    if not requests:
        print("Ошибка: не найдены запросы в input.txt")
        return

    print(f"Загружено: {len(cities)} городов, {len(roads)} дорог, {len(requests)} запросов")

    graph = build_graph(roads)

    name_to_id = {name: id for id, name in cities.items()}
    results = []

    for start_name, end_name, priorities in requests:
        print(f"\nОбработка запроса: {start_name} -> {end_name}")

        start_id = name_to_id.get(start_name)
        end_id = name_to_id.get(end_name)

        if start_id is None:
            print(f"  Ошибка: город '{start_name}' не найден")
            continue
        if end_id is None:
            print(f"  Ошибка: город '{end_name}' не найден")
            continue

        optimal_paths = {}
        for criterion in ["Д", "В", "С"]:
            path, metrics = dijkstra(graph, start_id, end_id, criterion)
            optimal_paths[criterion] = (path, metrics)
            print(f"  {criterion}: {'найден' if path else 'не найден'}")

        compromise_path, compromise_metrics = find_compromise_path(
            graph, start_id, end_id, priorities
        )

        results.append({
            'start_name': start_name,
            'end_name': end_name,
            'optimal_paths': optimal_paths,
            'compromise': (compromise_path, compromise_metrics),
            'priorities': priorities
        })

    output_lines = []

    for result in results:
        start_name = result['start_name']
        end_name = result['end_name']
        optimal_paths = result['optimal_paths']
        compromise_path, compromise_metrics = result['compromise']
        priorities = result['priorities']

        for criterion in ["Д", "В", "С"]:
            if criterion in optimal_paths:
                path, metrics = optimal_paths[criterion]
                if path:
                    city_names = [cities[node_id] for node_id in path]
                    path_str = " -> ".join(city_names)

                    if criterion == "Д":
                        prefix = "ДЛИНА"
                    elif criterion == "В":
                        prefix = "ВРЕМЯ"
                    else:
                        prefix = "СТОИМОСТЬ"

                    output_lines.append(
                        f"{prefix}: {path_str} | Д={metrics[0]}, В={metrics[1]}, С={metrics[2]}"
                    )
                else:
                    output_lines.append(f"{criterion}: Маршрут не найден")

        if compromise_path:
            city_names = [cities[node_id] for node_id in compromise_path]
            path_str = " -> ".join(city_names)
            output_lines.append(
                f"КОМПРОМИСС: {path_str} | Д={compromise_metrics[0]}, В={compromise_metrics[1]}, С={compromise_metrics[2]}"
            )
        else:
            output_lines.append("КОМПРОМИСС: Маршрут не найден")

        output_lines.append("")

    with open("output.txt", "w", encoding="utf-8") as f:
        for line in output_lines:
            f.write(line + "\n")

    print(f"\nРезультаты записаны в output.txt ({len(output_lines)} строк)")

    print("\nПервые строки output.txt:")
    for i in range(min(10, len(output_lines))):
        print(f"  {output_lines[i]}")


if __name__ == "__main__":
    main()