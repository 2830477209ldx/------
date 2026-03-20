"""
Unit tests for KnowledgeGraph.

Tests cover:
- Node operations
- Edge operations
- Search functionality
- Path finding
"""

import pytest
import numpy as np

from ikaros.core.knowledge.graph import (
    KnowledgeGraph,
    KnowledgeNode,
    KnowledgeEdge,
    NodeType,
    EdgeType,
)


class TestKnowledgeNode:
    
    def test_create_node(self):
        node = KnowledgeNode.create(
            node_type=NodeType.CONCEPT,
            content="Test concept",
        )
        assert node.node_type == NodeType.CONCEPT
        assert node.content == "Test concept"
        assert node.id is not None
        
    def test_node_access_increments_count(self):
        node = KnowledgeNode.create(NodeType.CONCEPT, "test")
        initial = node.access_count
        node.access()
        assert node.access_count == initial + 1
        
    def test_node_to_dict(self):
        node = KnowledgeNode.create(NodeType.CONCEPT, "test")
        data = node.to_dict()
        assert data["node_type"] == "concept"
        assert data["content"] == "test"
        
    def test_node_from_dict(self):
        node = KnowledgeNode.create(NodeType.CONCEPT, "test")
        data = node.to_dict()
        restored = KnowledgeNode.from_dict(data)
        assert restored.content == node.content


class TestKnowledgeEdge:
    
    def test_create_edge(self):
        edge = KnowledgeEdge.create(
            source_id="node1",
            target_id="node2",
            edge_type=EdgeType.RELATED_TO,
        )
        assert edge.source_id == "node1"
        assert edge.target_id == "node2"
        assert edge.edge_type == EdgeType.RELATED_TO
        
    def test_edge_to_dict(self):
        edge = KnowledgeEdge.create("n1", "n2", EdgeType.CAUSES)
        data = edge.to_dict()
        assert data["edge_type"] == "causes"


class TestKnowledgeGraph:
    
    def test_create_graph(self):
        graph = KnowledgeGraph("test")
        assert graph.name == "test"
        assert graph.node_count == 0
        
    def test_add_node(self):
        graph = KnowledgeGraph()
        node = KnowledgeNode.create(NodeType.CONCEPT, "test")
        node_id = graph.add_node(node)
        assert graph.node_count == 1
        assert node_id == node.id
        
    def test_create_node(self):
        graph = KnowledgeGraph()
        node_id = graph.create_node(NodeType.CONCEPT, "test")
        assert graph.node_count == 1
        assert node_id is not None
        
    def test_get_node(self):
        graph = KnowledgeGraph()
        node_id = graph.create_node(NodeType.CONCEPT, "test")
        node = graph.get_node(node_id)
        assert node is not None
        assert node.content == "test"
        
    def test_get_nonexistent_node(self):
        graph = KnowledgeGraph()
        node = graph.get_node("nonexistent")
        assert node is None
        
    def test_delete_node(self):
        graph = KnowledgeGraph()
        node_id = graph.create_node(NodeType.CONCEPT, "test")
        result = graph.delete_node(node_id)
        assert result is True
        assert graph.node_count == 0
        
    def test_add_edge(self):
        graph = KnowledgeGraph()
        n1 = graph.create_node(NodeType.CONCEPT, "n1")
        n2 = graph.create_node(NodeType.CONCEPT, "n2")
        edge = KnowledgeEdge.create(n1, n2, EdgeType.RELATED_TO)
        edge_id = graph.add_edge(edge)
        assert graph.edge_count == 1
        
    def test_create_edge(self):
        graph = KnowledgeGraph()
        n1 = graph.create_node(NodeType.CONCEPT, "n1")
        n2 = graph.create_node(NodeType.CONCEPT, "n2")
        edge_id = graph.create_edge(n1, n2, EdgeType.CAUSES)
        assert graph.edge_count == 1
        
    def test_get_neighbors(self):
        graph = KnowledgeGraph()
        n1 = graph.create_node(NodeType.CONCEPT, "n1")
        n2 = graph.create_node(NodeType.CONCEPT, "n2")
        graph.create_edge(n1, n2, EdgeType.RELATED_TO)
        neighbors = graph.get_neighbors(n1)
        assert len(neighbors) == 1
        assert neighbors[0].content == "n2"
        
    def test_search_by_content(self):
        graph = KnowledgeGraph()
        graph.create_node(NodeType.CONCEPT, "apple fruit")
        graph.create_node(NodeType.CONCEPT, "banana fruit")
        graph.create_node(NodeType.CONCEPT, "car vehicle")
        
        results = graph.search_by_content("fruit")
        assert len(results) == 2
        
    def test_get_nodes_by_type(self):
        graph = KnowledgeGraph()
        graph.create_node(NodeType.CONCEPT, "c1")
        graph.create_node(NodeType.CONCEPT, "c2")
        graph.create_node(NodeType.FACT, "f1")
        
        concepts = graph.get_nodes_by_type(NodeType.CONCEPT)
        assert len(concepts) == 2
        
    def test_find_path(self):
        graph = KnowledgeGraph()
        n1 = graph.create_node(NodeType.CONCEPT, "n1")
        n2 = graph.create_node(NodeType.CONCEPT, "n2")
        n3 = graph.create_node(NodeType.CONCEPT, "n3")
        graph.create_edge(n1, n2, EdgeType.RELATED_TO)
        graph.create_edge(n2, n3, EdgeType.RELATED_TO)
        
        path = graph.find_path(n1, n3)
        assert path is not None
        assert len(path) == 3
        
    def test_find_path_no_connection(self):
        graph = KnowledgeGraph()
        n1 = graph.create_node(NodeType.CONCEPT, "n1")
        n2 = graph.create_node(NodeType.CONCEPT, "n2")
        
        path = graph.find_path(n1, n2)
        assert path is None
        
    def test_get_statistics(self):
        graph = KnowledgeGraph()
        graph.create_node(NodeType.CONCEPT, "c1")
        graph.create_node(NodeType.FACT, "f1")
        
        stats = graph.get_statistics()
        assert stats["node_count"] == 2
        
    def test_clear(self):
        graph = KnowledgeGraph()
        graph.create_node(NodeType.CONCEPT, "c1")
        graph.clear()
        assert graph.node_count == 0
        
    def test_to_dict(self):
        graph = KnowledgeGraph()
        graph.create_node(NodeType.CONCEPT, "test")
        data = graph.to_dict()
        assert "nodes" in data
        assert "edges" in data
        
    def test_from_dict(self):
        graph = KnowledgeGraph()
        n1 = graph.create_node(NodeType.CONCEPT, "n1")
        n2 = graph.create_node(NodeType.CONCEPT, "n2")
        graph.create_edge(n1, n2, EdgeType.RELATED_TO)
        
        data = graph.to_dict()
        restored = KnowledgeGraph.from_dict(data)
        assert restored.node_count == 2
        assert restored.edge_count == 1


class TestNodeType:
    
    def test_all_types_defined(self):
        types = [NodeType.CONCEPT, NodeType.FACT, NodeType.EXPERIENCE,
                 NodeType.SKILL, NodeType.EMOTION, NodeType.GOAL, NodeType.MEMORY]
        for t in types:
            assert isinstance(t.value, str)


class TestEdgeType:
    
    def test_all_types_defined(self):
        types = [EdgeType.IS_A, EdgeType.PART_OF, EdgeType.CAUSES,
                 EdgeType.RELATED_TO, EdgeType.DEPENDS_ON]
        for t in types:
            assert isinstance(t.value, str)
