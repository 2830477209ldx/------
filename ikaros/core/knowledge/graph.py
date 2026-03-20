"""
Knowledge Graph - Knowledge storage and relationship management for Ikaros.

The knowledge graph stores:
- Nodes: Concepts, facts, experiences, skills
- Edges: Relationships between nodes (is_a, part_of, causes, etc.)
- Attributes: Metadata and properties for each node
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional, Set, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import uuid
import json

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False


class NodeType(str, Enum):
    CONCEPT = "concept"
    FACT = "fact"
    EXPERIENCE = "experience"
    SKILL = "skill"
    EMOTION = "emotion"
    GOAL = "goal"
    MEMORY = "memory"


class EdgeType(str, Enum):
    IS_A = "is_a"
    PART_OF = "part_of"
    CAUSES = "causes"
    RELATED_TO = "related_to"
    DEPENDS_ON = "depends_on"
    CONTRADICTS = "contradicts"
    SUPPORTS = "supports"
    PRECEDES = "precedes"
    FOLLOWS = "follows"
    ASSOCIATED_WITH = "associated_with"


@dataclass
class KnowledgeNode:
    id: str
    node_type: NodeType
    content: str
    embedding: Optional[List[float]] = None
    attributes: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    access_count: int = 0
    importance: float = 0.5
    confidence: float = 1.0
    source: str = "unknown"
    
    @classmethod
    def create(
        cls,
        node_type: NodeType,
        content: str,
        attributes: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> "KnowledgeNode":
        return cls(
            id=str(uuid.uuid4()),
            node_type=node_type,
            content=content,
            attributes=attributes or {},
            **kwargs
        )
    
    def access(self) -> None:
        self.access_count += 1
        self.updated_at = datetime.now()
    
    def update_importance(self, delta: float) -> None:
        self.importance = max(0.0, min(1.0, self.importance + delta))
        self.updated_at = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "node_type": self.node_type.value,
            "content": self.content,
            "embedding": self.embedding,
            "attributes": self.attributes,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "access_count": self.access_count,
            "importance": self.importance,
            "confidence": self.confidence,
            "source": self.source,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "KnowledgeNode":
        return cls(
            id=data["id"],
            node_type=NodeType(data["node_type"]),
            content=data["content"],
            embedding=data.get("embedding"),
            attributes=data.get("attributes", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            access_count=data.get("access_count", 0),
            importance=data.get("importance", 0.5),
            confidence=data.get("confidence", 1.0),
            source=data.get("source", "unknown"),
        )


@dataclass
class KnowledgeEdge:
    id: str
    source_id: str
    target_id: str
    edge_type: EdgeType
    weight: float = 1.0
    attributes: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    confidence: float = 1.0
    
    @classmethod
    def create(
        cls,
        source_id: str,
        target_id: str,
        edge_type: EdgeType,
        weight: float = 1.0,
        attributes: Optional[Dict[str, Any]] = None,
    ) -> "KnowledgeEdge":
        return cls(
            id=str(uuid.uuid4()),
            source_id=source_id,
            target_id=target_id,
            edge_type=edge_type,
            weight=weight,
            attributes=attributes or {},
        )
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "source_id": self.source_id,
            "target_id": self.target_id,
            "edge_type": self.edge_type.value,
            "weight": self.weight,
            "attributes": self.attributes,
            "created_at": self.created_at.isoformat(),
            "confidence": self.confidence,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "KnowledgeEdge":
        return cls(
            id=data["id"],
            source_id=data["source_id"],
            target_id=data["target_id"],
            edge_type=EdgeType(data["edge_type"]),
            weight=data.get("weight", 1.0),
            attributes=data.get("attributes", {}),
            created_at=datetime.fromisoformat(data["created_at"]),
            confidence=data.get("confidence", 1.0),
        )


class KnowledgeGraph:
    def __init__(self, name: str = "default"):
        self._name = name
        self._nodes: Dict[str, KnowledgeNode] = {}
        self._edges: Dict[str, KnowledgeEdge] = {}
        self._outgoing: Dict[str, Set[str]] = {}
        self._incoming: Dict[str, Set[str]] = {}
        self._type_index: Dict[NodeType, Set[str]] = {}
        self._embedding_matrix: Optional[List[List[float]]] = None
        self._node_id_list: List[str] = []
    
    @property
    def name(self) -> str:
        return self._name
    
    @property
    def node_count(self) -> int:
        return len(self._nodes)
    
    @property
    def edge_count(self) -> int:
        return len(self._edges)
    
    def add_node(self, node: KnowledgeNode) -> str:
        if node.id in self._nodes:
            raise ValueError(f"Node {node.id} already exists")
        
        self._nodes[node.id] = node
        
        if node.node_type not in self._type_index:
            self._type_index[node.node_type] = set()
        self._type_index[node.node_type].add(node.id)
        
        if node.embedding is not None:
            self._add_to_embedding_matrix(node.id, node.embedding)
        
        return node.id
    
    def create_node(
        self,
        node_type: NodeType,
        content: str,
        attributes: Optional[Dict[str, Any]] = None,
        embedding: Optional[List[float]] = None,
        **kwargs
    ) -> str:
        node = KnowledgeNode.create(
            node_type=node_type,
            content=content,
            attributes=attributes,
            embedding=embedding,
            **kwargs
        )
        return self.add_node(node)
    
    def get_node(self, node_id: str) -> Optional[KnowledgeNode]:
        node = self._nodes.get(node_id)
        if node:
            node.access()
        return node
    
    def update_node(self, node_id: str, updates: Dict[str, Any]) -> bool:
        node = self._nodes.get(node_id)
        if not node:
            return False
        
        for key, value in updates.items():
            if hasattr(node, key) and key not in ["id", "node_type", "created_at"]:
                setattr(node, key, value)
        
        node.updated_at = datetime.now()
        return True
    
    def delete_node(self, node_id: str) -> bool:
        if node_id not in self._nodes:
            return False
        
        node = self._nodes[node_id]
        
        if node.node_type in self._type_index:
            self._type_index[node.node_type].discard(node_id)
        
        edges_to_delete = self._outgoing.get(node_id, set()) | self._incoming.get(node_id, set())
        for edge_id in edges_to_delete:
            self.delete_edge(edge_id)
        
        del self._nodes[node_id]
        
        self._remove_from_embedding_matrix(node_id)
        
        return True
    
    def add_edge(self, edge: KnowledgeEdge) -> str:
        if edge.id in self._edges:
            raise ValueError(f"Edge {edge.id} already exists")
        
        if edge.source_id not in self._nodes:
            raise ValueError(f"Source node {edge.source_id} does not exist")
        if edge.target_id not in self._nodes:
            raise ValueError(f"Target node {edge.target_id} does not exist")
        
        self._edges[edge.id] = edge
        
        if edge.source_id not in self._outgoing:
            self._outgoing[edge.source_id] = set()
        self._outgoing[edge.source_id].add(edge.id)
        
        if edge.target_id not in self._incoming:
            self._incoming[edge.target_id] = set()
        self._incoming[edge.target_id].add(edge.id)
        
        return edge.id
    
    def create_edge(
        self,
        source_id: str,
        target_id: str,
        edge_type: EdgeType,
        weight: float = 1.0,
        attributes: Optional[Dict[str, Any]] = None,
    ) -> str:
        edge = KnowledgeEdge.create(
            source_id=source_id,
            target_id=target_id,
            edge_type=edge_type,
            weight=weight,
            attributes=attributes,
        )
        return self.add_edge(edge)
    
    def get_edge(self, edge_id: str) -> Optional[KnowledgeEdge]:
        return self._edges.get(edge_id)
    
    def delete_edge(self, edge_id: str) -> bool:
        edge = self._edges.get(edge_id)
        if not edge:
            return False
        
        if edge.source_id in self._outgoing:
            self._outgoing[edge.source_id].discard(edge_id)
        if edge.target_id in self._incoming:
            self._incoming[edge.target_id].discard(edge_id)
        
        del self._edges[edge_id]
        return True
    
    def get_outgoing_edges(self, node_id: str) -> List[KnowledgeEdge]:
        edge_ids = self._outgoing.get(node_id, set())
        return [self._edges[eid] for eid in edge_ids if eid in self._edges]
    
    def get_incoming_edges(self, node_id: str) -> List[KnowledgeEdge]:
        edge_ids = self._incoming.get(node_id, set())
        return [self._edges[eid] for eid in edge_ids if eid in self._edges]
    
    def get_neighbors(
        self,
        node_id: str,
        edge_types: Optional[List[EdgeType]] = None,
        direction: str = "both"
    ) -> List[KnowledgeNode]:
        neighbors = []
        seen = set()
        
        if direction in ["out", "both"]:
            for edge in self.get_outgoing_edges(node_id):
                if edge_types and edge.edge_type not in edge_types:
                    continue
                if edge.target_id not in seen and edge.target_id in self._nodes:
                    neighbors.append(self._nodes[edge.target_id])
                    seen.add(edge.target_id)
        
        if direction in ["in", "both"]:
            for edge in self.get_incoming_edges(node_id):
                if edge_types and edge.edge_type not in edge_types:
                    continue
                if edge.source_id not in seen and edge.source_id in self._nodes:
                    neighbors.append(self._nodes[edge.source_id])
                    seen.add(edge.source_id)
        
        return neighbors
    
    def get_nodes_by_type(self, node_type: NodeType) -> List[KnowledgeNode]:
        node_ids = self._type_index.get(node_type, set())
        return [self._nodes[nid] for nid in node_ids if nid in self._nodes]
    
    def search_by_content(
        self,
        query: str,
        node_types: Optional[List[NodeType]] = None,
        limit: int = 10
    ) -> List[KnowledgeNode]:
        query_lower = query.lower()
        results = []
        
        for node in self._nodes.values():
            if node_types and node.node_type not in node_types:
                continue
            
            if query_lower in node.content.lower():
                results.append(node)
        
        results.sort(key=lambda n: n.importance, reverse=True)
        return results[:limit]
    
    def search_by_embedding(
        self,
        query_embedding: List[float],
        threshold: float = 0.75,
        limit: int = 10
    ) -> List[Tuple[KnowledgeNode, float]]:
        if not HAS_NUMPY or not self._embedding_matrix:
            return []
        
        query_vec = np.array(query_embedding)
        embeddings = np.array(self._embedding_matrix)
        
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        norms = np.where(norms == 0, 1, norms)
        normalized = embeddings / norms
        
        query_norm = np.linalg.norm(query_vec)
        if query_norm == 0:
            return []
        query_normalized = query_vec / query_norm
        
        similarities = np.dot(normalized, query_normalized)
        
        results = []
        for i, sim in enumerate(similarities):
            if sim >= threshold and i < len(self._node_id_list):
                node_id = self._node_id_list[i]
                if node_id in self._nodes:
                    results.append((self._nodes[node_id], float(sim)))
        
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:limit]
    
    def _add_to_embedding_matrix(self, node_id: str, embedding: List[float]) -> None:
        if self._embedding_matrix is None:
            self._embedding_matrix = []
            self._node_id_list = []
        
        self._embedding_matrix.append(embedding)
        self._node_id_list.append(node_id)
    
    def _remove_from_embedding_matrix(self, node_id: str) -> None:
        if node_id not in self._node_id_list:
            return
        
        idx = self._node_id_list.index(node_id)
        self._node_id_list.pop(idx)
        if self._embedding_matrix:
            self._embedding_matrix.pop(idx)
    
    def find_path(
        self,
        source_id: str,
        target_id: str,
        max_depth: int = 5
    ) -> Optional[List[str]]:
        if source_id not in self._nodes or target_id not in self._nodes:
            return None
        
        if source_id == target_id:
            return [source_id]
        
        visited = {source_id}
        queue = [(source_id, [source_id])]
        
        while queue:
            current, path = queue.pop(0)
            
            if len(path) > max_depth:
                continue
            
            for neighbor in self.get_neighbors(current):
                if neighbor.id == target_id:
                    return path + [target_id]
                
                if neighbor.id not in visited:
                    visited.add(neighbor.id)
                    queue.append((neighbor.id, path + [neighbor.id]))
        
        return None
    
    def get_subgraph(
        self,
        node_ids: List[str],
        include_edges: bool = True
    ) -> Tuple[List[KnowledgeNode], List[KnowledgeEdge]]:
        nodes = [self._nodes[nid] for nid in node_ids if nid in self._nodes]
        edges = []
        
        if include_edges:
            node_set = set(node_ids)
            for node_id in node_ids:
                for edge in self.get_outgoing_edges(node_id):
                    if edge.target_id in node_set:
                        edges.append(edge)
        
        return nodes, edges
    
    def get_statistics(self) -> Dict[str, Any]:
        type_counts = {
            t.value: len(ids) for t, ids in self._type_index.items()
        }
        
        edge_type_counts = {}
        for edge in self._edges.values():
            et = edge.edge_type.value
            edge_type_counts[et] = edge_type_counts.get(et, 0) + 1
        
        return {
            "name": self._name,
            "node_count": self.node_count,
            "edge_count": self.edge_count,
            "node_types": type_counts,
            "edge_types": edge_type_counts,
            "has_embeddings": self._embedding_matrix is not None,
        }
    
    def clear(self) -> None:
        self._nodes.clear()
        self._edges.clear()
        self._outgoing.clear()
        self._incoming.clear()
        self._type_index.clear()
        self._embedding_matrix = None
        self._node_id_list = []
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self._name,
            "nodes": [node.to_dict() for node in self._nodes.values()],
            "edges": [edge.to_dict() for edge in self._edges.values()],
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "KnowledgeGraph":
        graph = cls(name=data.get("name", "default"))
        
        for node_data in data.get("nodes", []):
            node = KnowledgeNode.from_dict(node_data)
            graph._nodes[node.id] = node
            
            if node.node_type not in graph._type_index:
                graph._type_index[node.node_type] = set()
            graph._type_index[node.node_type].add(node.id)
            
            if node.embedding is not None:
                graph._add_to_embedding_matrix(node.id, node.embedding)
        
        for edge_data in data.get("edges", []):
            edge = KnowledgeEdge.from_dict(edge_data)
            graph._edges[edge.id] = edge
            
            if edge.source_id not in graph._outgoing:
                graph._outgoing[edge.source_id] = set()
            graph._outgoing[edge.source_id].add(edge.id)
            
            if edge.target_id not in graph._incoming:
                graph._incoming[edge.target_id] = set()
            graph._incoming[edge.target_id].add(edge.id)
        
        return graph
    
    def __repr__(self) -> str:
        return f"KnowledgeGraph(name={self._name}, nodes={self.node_count}, edges={self.edge_count})"
    
    def __len__(self) -> int:
        return self.node_count
