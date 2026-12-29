"""
File Name: spatial_retrieval.py
Purpose: Location-aware search for SANDI resources (GEO-001)
Goals:
- Start from meaning-only (semantic) search scores
- Move nearby resources up when we know where the person is
- Move resources down when they are closed at the time the person needs help
- Explain each score (meaning, distance, open or closed) so results can be checked
Method (short):
1. Meaning score: how close the question and the resource text are (EmbeddingService + VectorDatabase)
2. Where is the person? Their shared location, or a downtown neighborhood named in the question
3. Nearness = exp(-distance / DISTANCE_SCALE_M): 1 when next door, about 0.37 at 1 km
4. Final score = meaning + DISTANCE_WEIGHT x nearness - CLOSED_PENALTY (only if known to be closed)
Architecture Decision:
Soft scores instead of hard filters: a far or closed place moves down but is never hidden,
because hours and locations in the data can be wrong
"""
import contextlib
import io
import math
from dataclasses import dataclass
from datetime import time

from system.models.resources import Resource
from system.rag.embeddings import EmbeddingService
from system.rag.vector_db import VectorDatabase
from system.resources.resource_text import resource_to_knowledge_item

#Default weights (meaning scores from the embedding model are roughly 0.1 to 0.8;
#the gap between the 1st and 3rd match is usually about 0.15)
DISTANCE_WEIGHT = 0.15  #how much being close can add
DISTANCE_SCALE_M = 1000.0  #1 km: about a 12-minute walk
CLOSED_PENALTY = 0.10  #how much being closed when needed takes away

#Approximate centers of downtown San Diego neighborhoods (WGS84), used when a question names one
NEIGHBORHOOD_CENTERS: dict[str, tuple[float, float]] = {
    "east village": (32.7125, -117.1530),
    "gaslamp": (32.7110, -117.1605),
    "marina": (32.7080, -117.1660),
    "columbia": (32.7185, -117.1665),
    "cortez": (32.7225, -117.1585),
    "little italy": (32.7240, -117.1690),
    "barrio logan": (32.6985, -117.1435),
    "sherman heights": (32.7105, -117.1405),
    "golden hill": (32.7175, -117.1365),
}

DAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
EARTH_RADIUS_M = 6_371_000.0


@dataclass(frozen=True)
class RankedResource:
    resource: Resource
    meaning_score: float  #semantic similarity to the question
    distance_m: float | None  #meters from the person, None if their location is unknown
    is_open: bool | None  #open when needed? None if time or hours are unknown
    final_score: float


"""
Location and hours helpers
"""
def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    #Straight-line (haversine) distance in meters between two WGS84 points
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


def find_neighborhood(text: str) -> tuple[float, float] | None:
    #Return the center of the first downtown neighborhood named in the text, if any
    lowered = text.lower()
    for name, center in NEIGHBORHOOD_CENTERS.items():
        if name in lowered:
            return center
    return None


def is_open_at(resource: Resource, day: str, at: time) -> bool | None:
    """
    True if open on that day and time, False if closed, None if hours are unknown.
    Overnight periods (closes earlier than opens) also count for the early hours of the next day.
    """
    if not resource.hours:
        return None
    previous_day = DAYS[(DAYS.index(day) - 1) % 7]
    for period in resource.hours:
        overnight = period.closes < period.opens
        if period.day == day:
            if overnight and at >= period.opens:
                return True
            if not overnight and period.opens <= at < period.closes:
                return True
        if overnight and period.day == previous_day and at < period.closes:
            return True
    return False


"""
Search
"""
class SpatialRetrieval:
    def __init__(self, resources: list[Resource], embedding_service: EmbeddingService,
                 distance_weight: float = DISTANCE_WEIGHT,
                 distance_scale_m: float = DISTANCE_SCALE_M,
                 closed_penalty: float = CLOSED_PENALTY) -> None:
        if not resources:
            raise ValueError("VALUE ERROR: resources list is empty")
        self.resources = {resource.id: resource for resource in resources}
        self.embedding_service = embedding_service
        self.distance_weight = distance_weight
        self.distance_scale_m = distance_scale_m
        self.closed_penalty = closed_penalty

        self.vector_db = VectorDatabase()
        items = [resource_to_knowledge_item(resource) for resource in resources]
        with contextlib.redirect_stdout(io.StringIO()):  #VectorDatabase prints debug lines
            self.vector_db.add(items, embedding_service.embed_documents([item.summary for item in items]))

    def meaning_scores(self, query: str) -> dict[str, float]:
        #Semantic similarity of the question to every resource
        query_vector = self.embedding_service.embed_query(query)
        with contextlib.redirect_stdout(io.StringIO()):
            results = self.vector_db.search(query_vector, top_k=self.vector_db.count())
        return {result.items.id: float(result.similarity_score) for result in results}

    def rank(self, query: str, latitude: float | None = None, longitude: float | None = None,
             day: str | None = None, at: time | None = None,
             use_location: bool = True, use_hours: bool = True) -> list[RankedResource]:
        """
        Rank every resource for one question, best first.
        With use_location=False and use_hours=False this is plain meaning-only search.
        """
        #Where is the person? Shared location first, then a neighborhood named in the question
        location = (latitude, longitude) if latitude is not None and longitude is not None else None
        if location is None and use_location:
            location = find_neighborhood(query)

        ranked = []
        for resource_id, meaning in self.meaning_scores(query).items():
            resource = self.resources[resource_id]
            final = meaning

            distance = None
            if use_location and location is not None:
                distance = distance_m(location[0], location[1], resource.latitude, resource.longitude)
                final += self.distance_weight * math.exp(-distance / self.distance_scale_m)

            open_now = None
            if use_hours and day is not None and at is not None:
                open_now = is_open_at(resource, day, at)
                if open_now is False:
                    final -= self.closed_penalty

            ranked.append(RankedResource(resource, meaning, distance, open_now, final))

        return sorted(ranked, key=lambda item: item.final_score, reverse=True)
