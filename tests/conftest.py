import dataclasses

import pytest

from amls import datagen, loop


def offering(ctx, *names):
    """The same workspace under a flow that also offers the trainer these tools. Nothing on disk changes."""
    flow = {**ctx.flow, "trainer": {**ctx.flow["trainer"], "offers": list(names)}}
    return dataclasses.replace(ctx, flow_now=flow)


@pytest.fixture(scope="session")
def problem(tmp_path_factory):
    root = tmp_path_factory.mktemp("data") / "quotes"
    datagen.generate("quotes", root, seed=7, n_train=40, n_val=20, n_test=20)
    return root


@pytest.fixture(scope="session")
def finished(problem, tmp_path_factory):
    """A complete simulated run: Round 0, three rounds, the locked test."""
    ws = tmp_path_factory.mktemp("runs") / "sim"
    ctx = loop.init(str(problem), str(ws), backend="sim", flow="classic", steps_per_round=4)
    loop.round0(ctx)
    for _ in range(3):
        loop.run_round(ctx)
    loop.final_test(ctx)
    return ctx


@pytest.fixture()
def fresh(problem, tmp_path):
    return loop.init(str(problem), str(tmp_path / "ws"), backend="sim", flow="classic")


@pytest.fixture(scope="session")
def dyn(problem, tmp_path_factory):
    """A complete simulated run on the dynamic flow: the trainer chooses its moves and may ask the senior."""
    ws = tmp_path_factory.mktemp("runs") / "dyn"
    ctx = loop.init(str(problem), str(ws), backend="sim", flow="dynamic")
    loop.round0(ctx)
    for _ in range(3):
        loop.run_round(ctx)
    loop.final_test(ctx)
    return ctx


@pytest.fixture(scope="session")
def full(problem, tmp_path_factory):
    """A complete simulated run on the full flow: notes, consolidation, test runs, groups, direction, suspects."""
    ws = tmp_path_factory.mktemp("runs") / "full"
    ctx = loop.init(str(problem), str(ws), backend="sim", flow="full")
    loop.round0(ctx)
    for _ in range(3):
        loop.run_round(ctx)
    loop.final_test(ctx)
    return ctx
