"""Scene registry for the SYMBIOTEX organic motion engine."""
from __future__ import annotations

from scripts.animation.scenes.banner import SPEC as BANNER_SPEC
from scripts.animation.scenes.banner import build_animated as build_banner
from scripts.animation.scenes.banner import build_still as build_banner_still
from scripts.animation.scenes.neural_network import SPEC as NEURAL_SPEC
from scripts.animation.scenes.neural_network import build_animated as build_neural
from scripts.animation.scenes.neural_network import build_still as build_neural_still
from scripts.animation.scenes.tendril_growth import SPEC as GROWTH_SPEC
from scripts.animation.scenes.tendril_growth import build_animated as build_growth
from scripts.animation.scenes.tendril_growth import build_still as build_growth_still

SCENES = {
    BANNER_SPEC.key: {
        "spec": BANNER_SPEC,
        "animated": build_banner,
        "still": build_banner_still,
    },
    GROWTH_SPEC.key: {
        "spec": GROWTH_SPEC,
        "animated": build_growth,
        "still": build_growth_still,
    },
    NEURAL_SPEC.key: {
        "spec": NEURAL_SPEC,
        "animated": build_neural,
        "still": build_neural_still,
    },
}

__all__ = ["SCENES"]
