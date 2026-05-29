from flask import Flask, render_template_string, request
import matplotlib.pyplot as plt
import networkx as nx
import os

app = Flask(__name__)

# Create static folder
if not os.path.exists("static"):
    os.makedirs("static")

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Bellman-Ford Visualization</title>

    <style>

        body{
            font-family: Arial;
            background:#f4f4f4;
            padding:20px;
        }

        .container{
            width:85%;
            margin:auto;
            background:white;
            padding:20px;
            border-radius:10px;
            box-shadow:0px 0px 10px gray;
        }

        h1{
            text-align:center;
            color:#333;
        }

        input, textarea{
            width:100%;
            padding:10px;
            margin-top:10px;
            margin-bottom:20px;
            border-radius:5px;
            border:1px solid #ccc;
            font-size:16px;
        }

        button{
            background:green;
            color:white;
            padding:10px 20px;
            border:none;
            border-radius:5px;
            cursor:pointer;
            font-size:16px;
        }

        button:hover{
            background:darkgreen;
        }

        pre{
            background:#222;
            color:#00ff00;
            padding:15px;
            border-radius:8px;
            overflow-x:auto;
            font-size:16px;
        }

        img{
            width:100%;
            margin-top:20px;
            border-radius:10px;
            border:2px solid #ccc;
        }

    </style>
</head>

<body>

<div class="container">

    <h1>Bellman-Ford Algorithm Visualization</h1>

    <form method="POST">

        <label>Number of Vertices</label>
        <input type="number" name="vertices" required>

        <label>Source Vertex</label>
        <input type="number" name="source" required>

        <label>
            Enter Edges (src dest weight)
            <br>
            One edge per line
        </label>

        <textarea
            name="edges"
            rows="10"
            placeholder="0 1 4
0 2 5
1 3 -3
2 1 6
2 4 2
3 5 4
4 3 1
4 5 9"
            required></textarea>

        <button type="submit">
            Run Bellman-Ford
        </button>

    </form>

    {% if output %}

        <h2>Output</h2>

        <pre>{{ output }}</pre>

        <h2>Graph Visualization</h2>

        <img src="{{ graph_url }}">

    {% endif %}

</div>

</body>
</html>
"""


# Edge Class
class Edge:

    def __init__(self, src, dest, weight):

        self.src = src
        self.dest = dest
        self.weight = weight


# Draw Graph Function
def draw_graph(edges, parent, V):

    G = nx.DiGraph()

    # Add nodes
    for i in range(V):
        G.add_node(i)

    # Add edges
    for edge in edges:

        G.add_edge(
            edge.src,
            edge.dest,
            weight=edge.weight
        )

    # Layout
    pos = nx.circular_layout(G)

    plt.figure(figsize=(10, 8))

    # Draw nodes
    nx.draw_networkx_nodes(
        G,
        pos,
        node_color='skyblue',
        node_size=2500
    )

    # Draw labels
    nx.draw_networkx_labels(
        G,
        pos,
        font_size=12,
        font_weight='bold'
    )

    # Draw normal edges
    nx.draw_networkx_edges(
        G,
        pos,
        edge_color='black',
        width=2,
        arrows=True,
        arrowsize=25,
        connectionstyle='arc3,rad=0.1'
    )

    # Draw edge labels
    edge_labels = nx.get_edge_attributes(
        G,
        'weight'
    )

    nx.draw_networkx_edge_labels(
        G,
        pos,
        edge_labels=edge_labels,
        font_color='red',
        font_size=11
    )

    # Highlight shortest path tree
    tree_edges = []

    for i in range(V):

        if parent[i] != -1:

            tree_edges.append(
                (parent[i], i)
            )

    nx.draw_networkx_edges(
        G,
        pos,
        edgelist=tree_edges,
        edge_color='red',
        width=4,
        arrows=True,
        arrowsize=30
    )

    plt.title(
        "Bellman-Ford Shortest Path Tree",
        fontsize=16
    )

    plt.axis('off')

    graph_path = "static/graph.png"

    plt.savefig(
        graph_path,
        bbox_inches='tight'
    )

    plt.close()

    return graph_path


# Bellman Ford Algorithm
def bellman_ford(V, edges, source):

    INF = float('inf')

    dist = [INF] * V
    parent = [-1] * V

    dist[source] = 0

    result = ""

    # Relaxation passes
    for i in range(V - 1):

        result += f"Pass {i+1}:\n"

        for edge in edges:

            if (dist[edge.src] != INF and
                dist[edge.src] + edge.weight <
                dist[edge.dest]):

                dist[edge.dest] = (
                    dist[edge.src] +
                    edge.weight
                )

                parent[edge.dest] = edge.src

        # Print distances
        for d in dist:

            if d == INF:
                result += "INF "
            else:
                result += str(d) + " "

        result += "\n\n"

    # Negative cycle check
    negative_cycle = False

    for edge in edges:

        if (dist[edge.src] != INF and
            dist[edge.src] + edge.weight <
            dist[edge.dest]):

            negative_cycle = True
            break

    result += "Final Distances:\n"

    for i in range(V):

        result += f"Vertex {i} = "

        if dist[i] == INF:
            result += "INF\n"
        else:
            result += str(dist[i]) + "\n"

    result += "\nPredecessor Array:\n"

    for i in range(V):

        result += f"Parent[{i}] = {parent[i]}\n"

    result += "\n"

    if negative_cycle:
        result += "Negative Weight Cycle Detected"
    else:
        result += "No Negative Weight Cycle"

    return result, parent


# Home Route
@app.route('/', methods=['GET', 'POST'])
def home():

    output = ""
    graph_url = ""

    if request.method == 'POST':

        try:

            V = int(request.form['vertices'])
            source = int(request.form['source'])

            # Correct line splitting
            edge_lines = (
                request.form['edges']
                .strip()
                .splitlines()
            )

            edges = []

            for line in edge_lines:

                if line.strip() == "":
                    continue

                parts = line.split()

                if len(parts) != 3:
                    continue

                src, dest, weight = map(
                    int,
                    parts
                )

                edges.append(
                    Edge(src, dest, weight)
                )

            # Debug print
            print("Edges Read:")

            for e in edges:
                print(e.src, e.dest, e.weight)

            output, parent = bellman_ford(
                V,
                edges,
                source
            )

            draw_graph(
                edges,
                parent,
                V
            )

            graph_url = "/static/graph.png"

        except Exception as e:

            output = "Error : " + str(e)

    return render_template_string(
        HTML,
        output=output,
        graph_url=graph_url
    )


if __name__ == '__main__':

    app.run(debug=True)
