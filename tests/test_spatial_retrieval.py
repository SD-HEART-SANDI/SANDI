"""
File Name: test_spatial_retrieval.py
Purpose: Unit tests for location-aware search (GEO-001)
Goals:
- Distances, neighborhood names and opening hours are handled correctly
- Nearby and open resources move up; far or closed ones move down but are not removed
- With location and hours turned off, results match meaning-only search
Uses a fake embedding service, so no model download
"""
from datetime import time

import numpy as np
import pytest

from system.models.resources import Resource
from system.rag.spatial_retrieval import (
    SpatialRetrieval, distance_m, find_neighborhood, is_open_at,
)


class FakeEmbeddingService:
    """Every resource scores 0.95 for meaning, except ones listed in boost (1.0, a small lead)."""
    def __init__(self, boost: tuple[str, ...] = ()):
        self.boost = boost

    def embed_documents(self, texts):
        vectors = [[1.0, 0.0] if any(name in text for name in self.boost) else [0.95, 0.3122]
                   for text in texts]
        return np.asarray(vectors, dtype=np.float32)

    def embed_query(self, query):
        return np.asarray([1.0, 0.0], dtype=np.float32)


def make_resource(resource_id, latitude, longitude, hours=()):
    return Resource(id=resource_id, name=f"Test place {resource_id}", category="food",
                    latitude=latitude, longitude=longitude, hours=hours, eligibility="Anyone",
                    source="Synthetic test data", last_verified="2026-11-01")


EAST_VILLAGE = (32.7125, -117.1530)
BARRIO_LOGAN = (32.6985, -117.1435)


"""
Helpers
"""
def test_distance_m():
    assert distance_m(*EAST_VILLAGE, *EAST_VILLAGE) == 0
    #East Village to Barrio Logan is about 1.8 km
    assert 1500 < distance_m(*EAST_VILLAGE, *BARRIO_LOGAN) < 2100


def test_find_neighborhood():
    assert find_neighborhood("Is there a food pantry in Barrio Logan?") == BARRIO_LOGAN
    assert find_neighborhood("shower near me") is None


def test_is_open_at_regular_and_unknown_hours():
    lunch = make_resource("food-001", *EAST_VILLAGE,
                          hours=[{"day": "mon", "opens": "11:00", "closes": "13:00"}])
    assert is_open_at(lunch, "mon", time(12, 0)) is True
    assert is_open_at(lunch, "mon", time(13, 0)) is False  #closing time counts as closed
    assert is_open_at(lunch, "tue", time(12, 0)) is False
    assert is_open_at(make_resource("food-002", *EAST_VILLAGE), "mon", time(12, 0)) is None


def test_is_open_at_overnight():
    shelter = make_resource("shelter-001", *EAST_VILLAGE,
                            hours=[{"day": "fri", "opens": "18:00", "closes": "07:00"}])
    assert is_open_at(shelter, "fri", time(22, 0)) is True
    assert is_open_at(shelter, "sat", time(6, 0)) is True  #still Friday night's stay
    assert is_open_at(shelter, "sat", time(8, 0)) is False
    assert is_open_at(shelter, "fri", time(12, 0)) is False


"""
Search
"""
def test_nearby_resource_moves_up():
    far = make_resource("food-001", *EAST_VILLAGE)
    near = make_resource("food-002", *BARRIO_LOGAN)
    search = SpatialRetrieval([far, near], FakeEmbeddingService(boost=("food-001",)))

    assert search.rank("food", use_location=False)[0].resource.id == "food-001"  #meaning only
    ranked = search.rank("food", latitude=BARRIO_LOGAN[0], longitude=BARRIO_LOGAN[1])
    assert [item.resource.id for item in ranked] == ["food-002", "food-001"]
    assert ranked[0].distance_m == pytest.approx(0, abs=1)


def test_neighborhood_in_question_is_used_as_location():
    far = make_resource("food-001", *EAST_VILLAGE)
    near = make_resource("food-002", *BARRIO_LOGAN)
    search = SpatialRetrieval([far, near], FakeEmbeddingService())
    assert search.rank("food in Barrio Logan")[0].resource.id == "food-002"


def test_closed_resource_moves_down_but_stays():
    closed = make_resource("food-001", *EAST_VILLAGE,
                           hours=[{"day": "mon", "opens": "11:00", "closes": "13:00"}])
    open_late = make_resource("food-002", *EAST_VILLAGE,
                              hours=[{"day": "mon", "opens": "21:00", "closes": "23:00"}])
    search = SpatialRetrieval([closed, open_late], FakeEmbeddingService(boost=("food-001",)))

    ranked = search.rank("food", day="mon", at=time(21, 30))
    assert [item.resource.id for item in ranked] == ["food-002", "food-001"]
    assert ranked[1].is_open is False  #still in the list, just lower


def test_everything_off_matches_meaning_only():
    resources = [make_resource("food-001", *EAST_VILLAGE), make_resource("food-002", *BARRIO_LOGAN)]
    search = SpatialRetrieval(resources, FakeEmbeddingService(boost=("food-001",)))
    ranked = search.rank("food", latitude=BARRIO_LOGAN[0], longitude=BARRIO_LOGAN[1],
                         day="mon", at=time(12, 0), use_location=False, use_hours=False)
    assert all(item.final_score == item.meaning_score for item in ranked)
    assert ranked[0].resource.id == "food-001"


def test_empty_resources_rejected():
    with pytest.raises(ValueError):
        SpatialRetrieval([], FakeEmbeddingService())
