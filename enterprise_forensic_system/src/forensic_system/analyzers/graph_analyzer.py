"""
Enterprise Forensic System - Graph Analysis
Advanced graph analytics for entity relationships and pattern detection
"""

from typing import Dict, List, Any, Set, Tuple, Optional
from dataclasses import dataclass, field
import networkx as nx
import numpy as np
from collections import defaultdict, Counter
from datetime import datetime, timezone

from ..utils.logging_config import get_logger
from ..utils.metrics import get_metrics_collector


logger = get_logger(__name__)
metrics = get_metrics_collector()


@dataclass
class Entity:
    """Entity representation"""
    id: str
    name: str
    entity_type: str  # person, company, wallet, patent, etc.
    attributes: Dict[str, Any] = field(default_factory=dict)
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None


@dataclass
class Relationship:
    """Relationship between entities"""
    source_id: str
    target_id: str
    relationship_type: str
    attributes: Dict[str, Any] = field(default_factory=dict)
    timestamp: Optional[datetime] = None
    weight: float = 1.0


class OmniDimensionalGraphAnalyzer:
    """
    Advanced graph analysis with multi-dimensional relationship mapping

    Supports multiple graph types:
    - Knowledge graph (semantic relationships)
    - Wallet graph (financial relationships)
    - Transaction graph (temporal financial flows)
    - Hypergraph (complex multi-party relationships)
    """

    def __init__(self):
        # Multiple graph types for different analysis perspectives
        self.knowledge_graph = nx.Graph()
        self.wallet_graph = nx.Graph()
        self.transaction_graph = nx.DiGraph()
        self.hypergraph = nx.MultiDiGraph()

        # Entity and relationship storage
        self.entities: Dict[str, Entity] = {}
        self.relationships: List[Relationship] = []

        # Analysis results cache
        self._centrality_cache: Dict[str, Dict] = {}
        self._community_cache: Dict[str, List] = {}

        logger.info("Initialized omnidimensional graph analyzer")

    def add_entity(
        self,
        entity_id: str,
        name: str,
        entity_type: str,
        **attributes
    ) -> Entity:
        """
        Add an entity to the graph system

        Args:
            entity_id: Unique entity identifier
            name: Entity name
            entity_type: Type of entity
            **attributes: Additional entity attributes

        Returns:
            Created Entity object
        """
        entity = Entity(
            id=entity_id,
            name=name,
            entity_type=entity_type,
            attributes=attributes,
            first_seen=datetime.now(timezone.utc)
        )

        self.entities[entity_id] = entity

        # Add to appropriate graphs
        node_attrs = {
            "name": name,
            "type": entity_type,
            **attributes
        }

        self.knowledge_graph.add_node(entity_id, **node_attrs)
        self.hypergraph.add_node(entity_id, **node_attrs)

        # Add to wallet graph if it's a financial entity
        if entity_type in ["wallet", "account", "address"]:
            self.wallet_graph.add_node(entity_id, **node_attrs)

        logger.debug(f"Added entity: {name} ({entity_type})", entity_id=entity_id)

        return entity

    def add_relationship(
        self,
        source_id: str,
        target_id: str,
        relationship_type: str,
        weight: float = 1.0,
        **attributes
    ) -> Relationship:
        """
        Add a relationship between entities

        Args:
            source_id: Source entity ID
            target_id: Target entity ID
            relationship_type: Type of relationship
            weight: Relationship strength/weight
            **attributes: Additional relationship attributes

        Returns:
            Created Relationship object
        """
        relationship = Relationship(
            source_id=source_id,
            target_id=target_id,
            relationship_type=relationship_type,
            weight=weight,
            attributes=attributes,
            timestamp=datetime.now(timezone.utc)
        )

        self.relationships.append(relationship)

        # Add to appropriate graphs
        edge_attrs = {
            "type": relationship_type,
            "weight": weight,
            **attributes
        }

        # Knowledge graph (undirected)
        self.knowledge_graph.add_edge(source_id, target_id, **edge_attrs)

        # Hypergraph (directed, can have multiple edges)
        self.hypergraph.add_edge(source_id, target_id, **edge_attrs)

        # Transaction graph (for financial relationships)
        if relationship_type in ["transaction", "transfer", "payment"]:
            self.transaction_graph.add_edge(source_id, target_id, **edge_attrs)

        # Wallet graph (for wallet-to-wallet connections)
        if self.entities.get(source_id) and self.entities.get(target_id):
            if (self.entities[source_id].entity_type in ["wallet", "account", "address"] and
                self.entities[target_id].entity_type in ["wallet", "account", "address"]):
                self.wallet_graph.add_edge(source_id, target_id, **edge_attrs)

        logger.debug(
            f"Added relationship: {source_id} -> {target_id} ({relationship_type})",
            weight=weight
        )

        return relationship

    def build_from_data(
        self,
        entities: List[Dict[str, Any]],
        relationships: List[Dict[str, Any]]
    ) -> None:
        """
        Build graphs from entity and relationship data

        Args:
            entities: List of entity dictionaries
            relationships: List of relationship dictionaries
        """
        logger.info(
            "Building graphs from data",
            entities=len(entities),
            relationships=len(relationships)
        )

        # Add all entities
        for entity_data in entities:
            self.add_entity(
                entity_id=entity_data.get("id"),
                name=entity_data.get("name"),
                entity_type=entity_data.get("type"),
                **{k: v for k, v in entity_data.items() if k not in ["id", "name", "type"]}
            )

        # Add all relationships
        for rel_data in relationships:
            self.add_relationship(
                source_id=rel_data.get("source_id"),
                target_id=rel_data.get("target_id"),
                relationship_type=rel_data.get("type"),
                weight=rel_data.get("weight", 1.0),
                **{k: v for k, v in rel_data.items() if k not in ["source_id", "target_id", "type", "weight"]}
            )

        # Update metrics
        self._update_graph_metrics()

        logger.info("Completed graph construction")

    def calculate_centrality(self, graph_type: str = "knowledge") -> Dict[str, float]:
        """
        Calculate centrality metrics for entities

        Args:
            graph_type: Which graph to analyze (knowledge, wallet, transaction)

        Returns:
            Dictionary of entity_id -> centrality score
        """
        graph = self._get_graph(graph_type)

        if not graph.nodes():
            return {}

        # Use PageRank for directed graphs, degree centrality for undirected
        if isinstance(graph, nx.DiGraph):
            centrality = nx.pagerank(graph, weight='weight')
        else:
            centrality = nx.degree_centrality(graph)

        # Cache results
        self._centrality_cache[graph_type] = centrality

        logger.debug(f"Calculated centrality for {graph_type} graph")

        return centrality

    def detect_communities(self, graph_type: str = "knowledge") -> List[Set[str]]:
        """
        Detect communities/clusters in the graph

        Args:
            graph_type: Which graph to analyze

        Returns:
            List of communities (sets of entity IDs)
        """
        graph = self._get_graph(graph_type)

        if not graph.nodes():
            return []

        # Use appropriate algorithm based on graph type
        if isinstance(graph, nx.DiGraph):
            # For directed graphs, convert to undirected for community detection
            undirected = graph.to_undirected()
            communities = nx.community.greedy_modularity_communities(undirected)
        else:
            communities = nx.community.greedy_modularity_communities(graph)

        communities_list = [set(c) for c in communities]

        # Cache results
        self._community_cache[graph_type] = communities_list

        logger.info(
            f"Detected {len(communities_list)} communities in {graph_type} graph",
            communities=len(communities_list)
        )

        return communities_list

    def find_shortest_paths(
        self,
        source_id: str,
        target_id: str,
        graph_type: str = "knowledge",
        max_paths: int = 5
    ) -> List[List[str]]:
        """
        Find shortest paths between two entities

        Args:
            source_id: Source entity ID
            target_id: Target entity ID
            graph_type: Which graph to search
            max_paths: Maximum number of paths to return

        Returns:
            List of paths (each path is a list of entity IDs)
        """
        graph = self._get_graph(graph_type)

        try:
            # Find all simple paths up to a reasonable length
            paths = list(nx.all_shortest_paths(graph, source_id, target_id))

            # Limit number of paths
            paths = paths[:max_paths]

            logger.debug(
                f"Found {len(paths)} shortest paths",
                source=source_id,
                target=target_id,
                graph_type=graph_type
            )

            return paths

        except nx.NetworkXNoPath:
            logger.debug(
                "No path found between entities",
                source=source_id,
                target=target_id
            )
            return []

    def analyze_subgraph(
        self,
        entity_ids: List[str],
        graph_type: str = "knowledge"
    ) -> Dict[str, Any]:
        """
        Analyze a subgraph containing specific entities

        Args:
            entity_ids: List of entity IDs to include
            graph_type: Which graph to analyze

        Returns:
            Subgraph analysis results
        """
        graph = self._get_graph(graph_type)
        subgraph = graph.subgraph(entity_ids)

        analysis = {
            "nodes": len(subgraph.nodes()),
            "edges": len(subgraph.edges()),
            "density": nx.density(subgraph),
            "is_connected": nx.is_connected(subgraph) if not isinstance(subgraph, nx.DiGraph) else nx.is_weakly_connected(subgraph),
        }

        if analysis["is_connected"]:
            if isinstance(subgraph, nx.DiGraph):
                analysis["diameter"] = nx.diameter(subgraph.to_undirected())
            else:
                analysis["diameter"] = nx.diameter(subgraph)

        logger.debug("Analyzed subgraph", **analysis)

        return analysis

    def detect_anomalies(self, graph_type: str = "knowledge") -> List[Dict[str, Any]]:
        """
        Detect anomalous patterns in the graph

        Args:
            graph_type: Which graph to analyze

        Returns:
            List of detected anomalies
        """
        graph = self._get_graph(graph_type)
        anomalies = []

        # Calculate centrality if not cached
        if graph_type not in self._centrality_cache:
            self.calculate_centrality(graph_type)

        centrality = self._centrality_cache[graph_type]

        # Detect highly central nodes (potential key players)
        if centrality:
            mean_centrality = np.mean(list(centrality.values()))
            std_centrality = np.std(list(centrality.values()))
            threshold = mean_centrality + 2 * std_centrality

            high_centrality_nodes = [
                node_id for node_id, score in centrality.items()
                if score > threshold
            ]

            if high_centrality_nodes:
                anomalies.append({
                    "type": "high_centrality",
                    "description": "Entities with unusually high centrality",
                    "entities": high_centrality_nodes,
                    "severity": "high"
                })

        # Detect isolated components
        if not isinstance(graph, nx.DiGraph):
            components = list(nx.connected_components(graph))
        else:
            components = list(nx.weakly_connected_components(graph))

        if len(components) > 1:
            # Find small isolated groups
            small_components = [c for c in components if len(c) < 5 and len(c) > 1]

            if small_components:
                anomalies.append({
                    "type": "isolated_groups",
                    "description": "Small isolated groups of entities",
                    "groups": [list(c) for c in small_components],
                    "severity": "medium"
                })

        logger.info(
            f"Detected {len(anomalies)} anomalies in {graph_type} graph",
            anomalies=len(anomalies)
        )

        return anomalies

    def perform_tetrahedral_decomposition(
        self,
        data_points: List[Any]
    ) -> List[Dict[str, Any]]:
        """
        Decompose omnidimensional data sphere into tetrahedral pyramids
        (Advanced mathematical optimization for data coverage)

        Args:
            data_points: List of data points to decompose

        Returns:
            List of tetrahedra with analysis
        """
        # This is a simplified implementation
        # Real tetrahedral decomposition would use advanced computational geometry

        tetrahedra = []
        n_points = len(data_points)

        # Group data points into sets of 4 for tetrahedra
        for i in range(0, n_points, 4):
            if i + 3 < n_points:
                vertices = data_points[i:i+4]

                tetrahedron = {
                    "vertices": vertices,
                    "volume": self._calculate_tetrahedron_volume(vertices),
                    "data_density": len(vertices) / 4.0,
                    "centroid": self._calculate_centroid(vertices)
                }

                tetrahedra.append(tetrahedron)

        logger.info(f"Created {len(tetrahedra)} tetrahedra from {n_points} data points")

        return tetrahedra

    def _calculate_tetrahedron_volume(self, vertices: List[Any]) -> float:
        """Calculate volume of tetrahedron (simplified)"""
        # In a real implementation, this would use proper 3D geometry
        return float(len(vertices))

    def _calculate_centroid(self, vertices: List[Any]) -> Dict[str, Any]:
        """Calculate centroid of tetrahedron"""
        return {"vertices": len(vertices)}

    def _get_graph(self, graph_type: str) -> nx.Graph:
        """Get graph by type"""
        graphs = {
            "knowledge": self.knowledge_graph,
            "wallet": self.wallet_graph,
            "transaction": self.transaction_graph,
            "hypergraph": self.hypergraph
        }

        graph = graphs.get(graph_type)

        if graph is None:
            raise ValueError(f"Unknown graph type: {graph_type}")

        return graph

    def _update_graph_metrics(self) -> None:
        """Update graph-related metrics"""
        for graph_type in ["knowledge", "wallet", "transaction", "hypergraph"]:
            graph = self._get_graph(graph_type)
            metrics.update_graph_stats(
                graph_type=graph_type,
                nodes=len(graph.nodes()),
                edges=len(graph.edges())
            )

    def get_statistics(self) -> Dict[str, Any]:
        """Get comprehensive graph statistics"""
        stats = {
            "entities": len(self.entities),
            "relationships": len(self.relationships),
            "graphs": {}
        }

        for graph_type in ["knowledge", "wallet", "transaction", "hypergraph"]:
            graph = self._get_graph(graph_type)

            stats["graphs"][graph_type] = {
                "nodes": len(graph.nodes()),
                "edges": len(graph.edges()),
                "density": nx.density(graph) if graph.nodes() else 0
            }

        return stats
