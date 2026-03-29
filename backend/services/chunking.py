import ast
import re


def chunk_code(content: str, path: str):
    """Return a list of chunks: each is dict {content, metadata}.
    For Python use AST to extract functions/classes. For others, split on common patterns.
    """
    chunks = []
    ext = path.split('.')[-1].lower()
    lines = content.splitlines()

    if ext == 'py':
        try:
            tree = ast.parse(content)
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    start = node.lineno - 1
                    end = getattr(node, 'end_lineno', None)
                    if end is None:
                        end = start + 1
                    snippet = "\n".join(lines[start:end])
                    meta = {"file": path, "name": getattr(node, 'name', None), "start_line": start + 1, "end_line": end}
                    chunks.append({"content": snippet, "metadata": meta})
        except Exception:
            pass

    if not chunks:
        # Generic splitter for JS/TS/Java: split at function/class keywords
        pattern = re.compile(r'^(\s*(function|class|def|export\s+function|public\s+class|const\s+[a-zA-Z0-9_]+\s*=\s*\() )', re.IGNORECASE)
        indices = [0]
        for i, line in enumerate(lines):
            if re.search(r'^(\s*(def |class |function |export |public |const ))', line):
                indices.append(i)
        indices.append(len(lines))
        for i in range(len(indices) - 1):
            start = indices[i]
            end = indices[i + 1]
            snippet = "\n".join(lines[start:end]).strip()
            if snippet:
                meta = {"file": path, "start_line": start + 1, "end_line": end}
                chunks.append({"content": snippet, "metadata": meta})

    return chunks
