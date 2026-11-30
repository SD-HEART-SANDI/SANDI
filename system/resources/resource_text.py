"""
File Name: resource_text.py
Purpose: Turn a SANDI Resource into searchable text and a KnowledgeItem for the vector database
Goals:
- Write one plain sentence block per resource (name, type, address, hours, who can use it)
- Wrap it as a KnowledgeItem so the existing EmbeddingService and VectorDatabase can search it
Architecture Decision:
Lives next to the resource code so the benchmark (EVAL-001) and later spatial search (GEO-001)
build the same text the same way
"""
from system.models.knowledge_items import KnowledgeItem
from system.models.resources import Resource

DAY_NAMES = {"mon": "Monday", "tue": "Tuesday", "wed": "Wednesday", "thu": "Thursday",
             "fri": "Friday", "sat": "Saturday", "sun": "Sunday"}


def hours_to_text(resource: Resource) -> str:
    #Example: "Monday 11:00-13:00; Wednesday 11:00-13:00"
    if not resource.hours:
        return "hours unknown"
    return "; ".join(f"{DAY_NAMES[period.day]} {period.opens:%H:%M}-{period.closes:%H:%M}"
                     for period in resource.hours)


def resource_to_text(resource: Resource) -> str:
    return (f"{resource.name}. "
            f"Service type: {resource.category}. "
            f"Address: {resource.address or 'not listed'}. "
            f"Open: {hours_to_text(resource)}. "
            f"Who can use it: {resource.eligibility}.")


def resource_to_knowledge_item(resource: Resource) -> KnowledgeItem:
    return KnowledgeItem(
        id=resource.id,
        name=resource.name,
        program=resource.name,
        category=resource.category,
        source=resource.source,
        summary=resource_to_text(resource),
        text=None,
    )
