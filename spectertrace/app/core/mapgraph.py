import networkx as nx

def build_relation_graph(edges):
    G = nx.Graph()
    for src, dst in edges:
        G.add_edge(src, dst)
    return G