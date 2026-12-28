"""Fixture-only snapshot and caller-origin controls, no language binding."""
import json
from pathlib import Path


def annotations(lab, cases, record, digest, compile_prg):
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
    source = Path(authored["unit"])
    original = source.read_bytes()
    before = b"DECLARE Sample( p AS CHARACTER ) AS CHARACTER"
    after = b"DECLARE Sample( p AS CHARACTER ) AS ARRAY"
    assert original.count(before) == 1
    try:
        source.write_bytes(original.replace(before, after))
        edited = compile_prg("catalog-signature-edit", authored["unit"], "-w3", "-es0", stage=87)
        assert edited["output"]["status"] == 0
    finally:
        source.write_bytes(original)
    reviewed = cases["catalog-w3"]
    assert reviewed["sha256"] == digest(source) != edited["sha256"]
    record("annotation-invalidation", 87, "snapshot-comparison", ["w3"],
           "Edição de assinatura na mesma unidade. Identidade de destino continua pendente.",
           reviewed=reviewed["sha256"], changed=edited["sha256"], output="pending-revalidation",
           independent_invalidation_controls={
               "transitive_ch": ["expanded-main-valid", "broken-header", "restored-header"],
               "product": ["boundary-1", "boundary-2"],
               "provider": ["provider-review-1", "provider-review-2"]})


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
