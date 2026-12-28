"""Expose names from the installed Core. No inference about stack behavior."""
from authority import load
from build import OBSERVER_ABI


def boundaries(data):
    frames = data.get("value_frames")
    if data.get("transport") != OBSERVER_ABI or not frames or "dynamic_variables" not in data:
        yield "coverage.instrumentation", "Recolha a unidade com a ABI atual.", []
        return
    if data["dynamic_variables"]:
        yield "dynamic.variable", "Confira o contexto das resoluções observadas.", data["dynamic_variables"]
    codes = {v:k for k,v in load()[1].items() if k.startswith("HB_P_") and k != "HB_P_LAST_PCODE"}
    macros = []
    for owner, frame in frames.items():
        if not frame.get("instructions"):
            yield "coverage.instrumentation", "Faltam instruções do frame.", [owner]
            continue
        for offset, end, opcode in frame["instructions"]:
            name = codes[opcode]
            if name.startswith("HB_P_MACRO"):
                macros.append(dict(owner=owner, offset=offset, end=end, opcode=opcode, name=name))
    if macros:
        yield "dynamic.macro", "Nome HB_P_MACRO observado. Execução e alvo desconhecidos.", macros
    yield "authority.stack", "Transferências de pilha e cobertura de blocos indisponíveis.", []
