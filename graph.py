from collections import defaultdict

def build_graph(schema):
    graph = defaultdict(list)

    for table, data in schema.items():
        for fk in data["fks"]:
            graph[fk["ref_table"]].append(table)

    return graph

def topo_sort(graph):
    visited = set()
    result = []

    def dfs(node):
        if node in visited:
            return
        visited.add(node)
        for nei in graph[node]:
            dfs(nei)
        result.append(node)

    for node in graph:
        dfs(node)

    return result[::-1]