
"""
File: system/models/knowledge_items.py
Component: The System
Task ID: DOC-XXX
Milestone: MS-01
Author: Tue (Dolphin) Tran

Purpose
-------

Design
------

Input
-----


Output
------


Dependencies
------------


Validation
----------
Run from the repository root:


Limitations
-----------

References
----------
GitHub Issue:

Technical Documentation:

"""

from dataclasses import dataclass
from system.models.documents import TextChunk

@dataclass(frozen=True) 
class KnowledgeItem:
    id: str #chunk_id
    name: str #program name
    program: str
    category: str
    source: str
    summary: str | None 
    text: TextChunk | None 

    @property # a built-in function that returns an object of the property class
    def searchable_text(self) -> str: #Determine which stored content to return
        """
        Return searchable content independently of
        the original knowledge domain
        """
        if self.text is not None:
            content = self.text.text #return text chunk's text
        else:
            content = self.summary

        if content is None or not content.strip():
            raise ValueError(
                f"KnowledgeItem {self.id} has no searchable content"
            )

        return content