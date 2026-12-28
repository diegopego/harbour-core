"""Coverage facts, independent of any external policy."""
MACROS = {*range(38, 48), 123, 124, 127, 146}


def boundaries(data):
    frames = data.get("value_frames")
    if not frames or "dynamic_variables" not in data:
        yield "coverage.instrumentation", "Confira a versão do observador e recolha a unidade.", []
    if data.get("dynamic_variables"):
        yield "dynamic.variable", "Confira as resoluções não lexicais no contexto de execução.", data["dynamic_variables"]
    macros, unsupported = [], []
    for owner, frame in (frames or {}).items():
        for offset, _, opcode, operation, _ in frame["instructions"]:
            record = dict(owner=owner, offset=offset, opcode=opcode)
            if opcode in MACROS:
                macros.append(record)
            elif operation == "unsupported":
                unsupported.append(record)
    if macros:
        yield "dynamic.macro", "Confira a resolução dinâmica da macro em execução.", macros
    if unsupported:
        yield "coverage.opcode", "Confira a cobertura de instruções no observador.", unsupported
