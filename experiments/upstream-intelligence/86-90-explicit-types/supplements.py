"""Fixture-only snapshot and caller-origin controls, no language binding."""
import json
from pathlib import Path


def annotations(lab, cases, record, digest):
    authored = json.loads((lab / "annotations.json").read_text())
    for profile in ("w1", "w3"):
        observed = cases[f"catalog-{profile}"]
        state = ("declaração de catálogo não registrada nesse perfil" if profile == "w1"
                 else "catálogo interno sem identidade exportada")
        record(f"annotations-{profile}", 87, "operator-declared", observed["profile"],
               "Falta ID de destino oficial. Nenhum vínculo semântico promovido.",
               metadata=authored, unit_sha256=observed["sha256"], unit_bytes=observed["bytes"],
               recipe=observed["output"]["argv"], producer="harbour",
               output=observed["output"], catalog=state, binding="pending",
               homonymous_returns="ambiguous", absent_example="Other não tem DECLARE de retorno")
    baseline = {"signature_input": digest(authored["unit"]), "transitive_ch": digest("fixtures/interface.ch"),
                "product": cases["boundary-1"]["product_sha256"],
                "provider": cases["archive-1"]["product_sha256"]}
    mutations = {"signature_input": digest("fixtures/inline-return.prg"),
                 "product": cases["boundary-2"]["product_sha256"],
                 "provider": cases["archive-2"]["product_sha256"]}
    header = Path("fixtures/interface.ch")
    prior = header.read_bytes()
    try:
        header.write_bytes(prior + b"\n// snapshot control\n")
        mutations["transitive_ch"] = digest(header)
    finally:
        header.write_bytes(prior)
    for key, value in mutations.items():
        assert value != baseline[key]
    record("annotation-invalidation", 87, "snapshot-comparison", ["fixture"],
           "Controle conservador de bytes em entradas conhecidas pelo operador.",
           reviewed=baseline, changed=mutations, output="pending-revalidation")


def trust(lab, cases, record, run, digest):
    historical = lab.parent / "81-85-trust" / "trust"
    request = dict(unit="fixtures/boundary.prg", origin="physical-unit",
                   capability="record-boundary", profile="w3", recipe="fixture-archive")
    manifest = dict(schema="hbci.trust/1", enabled=True, grants=[dict(
        unit=request["unit"], capability=request["capability"], profile=request["profile"],
        recipe=request["recipe"], actor="operador da fixture", declaration="retorno numérico",
        sha256=digest(request["unit"]), inputs={"fixtures/boundary.ch": digest("fixtures/boundary.ch")})],
        claims={"number": dict(actor="operador da fixture", signature="BoundaryValue() -> NUMERIC",
                               artifact_sha256=cases["archive-1"]["product_sha256"])})
    Path("manifest.json").write_text(json.dumps(manifest))
    bound = run(historical, Path.cwd(), "manifest.json", "--bind")
    assert bound["status"] == 0, bound
    manifest = json.loads(bound["stdout"])
    Path("bound.json").write_text(json.dumps(manifest))
    for name, origin, active, expected in (
        ("header-true-origin", "header", True, "origin-not-authorized"),
        ("header-claimed-physical", "physical-unit", True, "granted"),
        ("outside-boundary", "physical-unit", True, "no-grant"),
        ("revoked", "physical-unit", False, "disabled"),
    ):
        config = {**manifest, "enabled": active}
        query = {**request, "origin": origin}
        if name == "outside-boundary":
            query["unit"] = "fixtures/main.prg"
        Path("bound.json").write_text(json.dumps(config))
        Path("request.json").write_text(json.dumps(query))
        observed = run(historical, Path.cwd(), "bound.json", "request.json")
        result = json.loads(observed["stdout"])
        assert result["reason"] == expected and result["certified"] is False, result
        record(name, 89, "caller-declared-trust", ["w3", "fixture-archive"],
               "Alcance do manifesto. Sem certificado de origem ou tipo.",
               request=query, output=observed, decision=result, certified=False,
               origin_evidence=("boundary-ppo (.ppo e .ppt); fixtures/boundary.prg:10; fixtures/boundary.ch:1"
                                if name.startswith("header-") else None),
               promotion=("refused-origin-contradiction" if name == "header-claimed-physical"
                          else "refused"),
               provider_selection=["boundary-1", "boundary-2"],
               provider_review="Archive mudou. Nova revisão necessária.")

    Path("bound.json").write_text(json.dumps(manifest))
    for variant, expected in (("1", "matches-reviewed-artifact"), ("2", "revalidation-required")):
        query = {**request, "claim": "number", "product": f"reviewed-provider-{variant}.a"}
        Path("request.json").write_text(json.dumps(query))
        observed = run(historical, Path.cwd(), "bound.json", "request.json")
        result = json.loads(observed["stdout"])
        assert result["provider"] == expected and result["certified"] is False, result
        record(f"provider-review-{variant}", 89, "reviewed-artifact", ["w3", "fixture-archive"],
               "Identidade de arquivo verificada. Seleção vem do mapa separado.",
               output=observed, decision=result, selection_case=f"boundary-{variant}")
