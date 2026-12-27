"""Validate the synchronous private VM transport before correlating any evidence."""
from transport import require


def decode_vm(stream, session, artifact, sends):
    records = []
    expected = ["begin", *[kind for _ in sends for kind in ("send-begin", "send-end")], "end"]
    boundaries = []
    active = 0
    for line in stream.splitlines():
        fields = line.split()
        if not fields or fields[0] != "hbci-vm":
            continue
        require(len(fields) >= 7, "VM: registro truncado")
        _, version, source, product, seq, send, kind, *payload = fields
        require(version == "1", "VM: versão incompatível")
        require(source == session and product == artifact, "VM: sessão ou artefato divergente")
        require(seq == str(len(records) + 1), "VM: lacuna, duplicação ou reordenação")
        if kind in {"begin", "end", "send-begin", "send-end"}:
            require(not payload and len(boundaries) < len(expected)
                    and kind == expected[len(boundaries)], "VM: fronteira inesperada")
            if kind == "send-begin":
                active = sends[(len(boundaries) - 1) // 2]
            require(send == str(active), "VM: identidade de envio divergente")
            if kind == "send-end":
                active = 0
            boundaries.append(kind)
        else:
            require(active and send == str(active), "VM: evento fora do envio")
        records.append((kind, int(send), payload))
    require(boundaries == expected and records[-1][0] == "end", "VM: sessão incompleta")
    return records
