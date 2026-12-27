import domain as d, pytest


def test_residual():
    x = dict(kind="Risks", data=dict(zip(d.forms["Risks"], d.seed[1][1:])))
    d.analyze([x])
    assert x["score"] == 12 and x["label"] == "Moderate"
    x["data"]["Likelihood"] = "1"
    with pytest.raises(ValueError):
        d.analyze([x])
