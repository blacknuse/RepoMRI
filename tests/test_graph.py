from repomri.graph import build_dependency_graph, strongly_connected_components
from repomri.model import FileInfo


def file(path: str, imports: list[str], language: str = "Python") -> FileInfo:
    return FileInfo(path=path, language=language, lines=10, size=100, imports=imports)


def test_python_dependency_graph_resolves_src_layout():
    files = [
        file("src/demo/a.py", ["demo.b"]),
        file("src/demo/b.py", ["demo.c"]),
        file("src/demo/c.py", []),
    ]
    graph = build_dependency_graph(files)
    assert graph["src/demo/a.py"] == {"src/demo/b.py"}
    assert graph["src/demo/b.py"] == {"src/demo/c.py"}
    assert files[1].incoming == 1


def test_python_relative_import_resolves():
    files = [file("pkg/a.py", [".b"]), file("pkg/b.py", [])]
    graph = build_dependency_graph(files)
    assert graph["pkg/a.py"] == {"pkg/b.py"}


def test_js_relative_import_resolves_index():
    files = [
        file("web/a.ts", ["./feature"], "TypeScript"),
        file("web/feature/index.ts", [], "TypeScript"),
    ]
    graph = build_dependency_graph(files)
    assert graph["web/a.ts"] == {"web/feature/index.ts"}


def test_cycle_detection_returns_groups():
    files = [file("a.py", ["b"]), file("b.py", ["c"]), file("c.py", ["a"])]
    graph = build_dependency_graph(files)
    assert strongly_connected_components(graph) == [["a.py", "b.py", "c.py"]]


def test_cycle_detection_handles_large_graph_without_recursion_error():
    size = 5000
    graph = {f"f{i}.py": {f"f{i + 1}.py"} if i + 1 < size else set() for i in range(size)}
    assert strongly_connected_components(graph) == []


def test_shared_dependency_dag_is_not_reported_as_cycle():
    graph = {
        "a.py": {"model.py"},
        "b.py": {"model.py"},
        "model.py": set(),
    }
    assert strongly_connected_components(graph) == []


def test_cross_edge_dag_is_not_reported_as_cycle():
    graph = {
        "a": {"b", "c"},
        "b": {"c"},
        "c": set(),
    }
    assert strongly_connected_components(graph) == []
