"""
Veto Graph Analyzer Module

This module provides the VetoGraphAnalyzer class which handles
graph algorithms and cycle detection for deadlock resolution.

Separated from deadlock_resolver.py to improve maintainability
and follow single responsibility principle.
"""
import asyncio
import logging
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, field
from collections import defaultdict

from datetime import datetime, timedelta

logger = logging.getLogger("veto_graph_analyzer")


@dataclass
class VetoNode:
    """Node in the veto dependency graph"""
    project_id: str
    project_name: str
    veto_count: int = 0
    is_vetoed_by: Set[str] = field(default_factory=set)
    vetos: Set[str] = field(default_factory=set)


class VetoGraph:
    """Graph representing veto dependencies between projects"""
    
    def __init__(self):
        self.nodes: Dict[str, VetoNode] = {}
        self.edges: Dict[str, Set[str]] = defaultdict(set)  # project -> projects it vetoes
    
    def add_node(self, project_id: str, project_name: str = "") -> VetoNode:
        """Add a project node to the graph"""
        if project_id not in self.nodes:
            self.nodes[project_id] = VetoNode(
                project_id=project_id,
                project_name=project_name or project_id
            )
        return self.nodes[project_id]
    
    def add_veto(self, from_project: str, to_project: str):
        """Add a veto edge (from_project vetoes to_project)"""
        # Add nodes if they don't exist
        self.add_node(from_project)
        self.add_node(to_project)
        
        # Add veto relationship
        self.nodes[from_project].vetos.add(to_project)
        self.nodes[to_project].is_vetoed_by.add(from_project)
        self.nodes[to_project].veto_count += 1
        
        # Add edge
        self.edges[from_project].add(to_project)
    
    def get_neighbors(self, project_id: str) -> Set[str]:
        """Get projects that this project vetoes"""
        return self.edges.get(project_id, set())
    
    def get_reverse_neighbors(self, project_id: str) -> Set[str]:
        """Get projects that veto this project"""
        if project_id in self.nodes:
            return self.nodes[project_id].is_vetoed_by
        return set()
    
    def find_cycles(self) -> List[List[str]]:
        """Find all cycles in the veto graph using DFS"""
        cycles = []
        visited = set()
        rec_stack = []
        
        def dfs(node: str):
            visited.add(node)
            rec_stack.append(node)
            
            for neighbor in self.get_neighbors(node):
                if neighbor not in visited:
                    dfs(neighbor)
                elif neighbor in rec_stack:
                    # Found cycle
                    cycle_start = rec_stack.index(neighbor)
                    cycle = rec_stack[cycle_start:] + [neighbor]
                    cycles.append(cycle)
            
            rec_stack.pop()
        
        for node in self.nodes:
            if node not in visited:
                dfs(node)
        
        return cycles
    
    def calculate_deadlock_risk(self) -> float:
        """Calculate overall deadlock risk score (0-1)"""
        if not self.nodes:
            return 0.0
        
        # Factor 1: Cycle presence
        cycles = self.find_cycles()
        cycle_factor = min(1.0, len(cycles) * 0.3)
        
        # Factor 2: Veto density
        total_possible = len(self.nodes) * (len(self.nodes) - 1)
        actual_edges = sum(len(v) for v in self.edges.values())
        density_factor = actual_edges / total_possible if total_possible > 0 else 0.0
        
        # Factor 3: High-veto projects
        max_vetoes = max((n.veto_count for n in self.nodes.values()), default=0)
        high_veto_factor = min(1.0, max_vetoes / 5.0)
        
        # Weighted combination
        risk_score = (cycle_factor * 0.5) + (density_factor * 0.3) + (high_veto_factor * 0.2)
        
        return risk_score


class VetoGraphAnalyzer:
    """
    Handles graph algorithms and cycle detection for deadlock resolution.
    
    This class is extracted from DeadlockResolver to follow single
    responsibility principle and improve maintainability.
    """
    
    def __init__(self, audit_logger=None):
        self.audit_logger = audit_logger
    
    async def build_veto_graph(self, days: int = 30) -> VetoGraph:
        """
        Build veto dependency graph from recent veto history.
        
        Args:
            days: Number of days to look back for veto history
            
        Returns:
            VetoGraph with current veto relationships
        """
        graph = VetoGraph()
        
        if not self.audit_logger:
            logger.warning("No audit logger provided, returning empty graph")
            return graph
        
        try:
            recent_vetoes = await self.audit_logger.query(
                action="veto_asserted",
                start_time=datetime.utcnow() - timedelta(days=days),
                limit=1000
            )
            
            for veto in recent_vetoes:
                from_project = veto.get("actor_id", "")
                to_project = veto.get("resource_id", "")
                
                if from_project and to_project:
                    graph.add_veto(from_project, to_project)
        
        except Exception as e:
            logger.warning(f"Failed to build veto graph: {e}")
        
        return graph
    
    def analyze_proposed_veto(
        self, 
        graph: VetoGraph, 
        from_project: str, 
        to_project: str
    ) -> Dict:
        """
        Analyze if proposed veto would create deadlock.
        
        Args:
            graph: Current veto graph
            from_project: Project asserting veto
            to_project: Project being vetoed
            
        Returns:
            Analysis result with risk assessment
        """
        if not from_project or not to_project:
            return {
                "would_create_cycle": False,
                "risk_score": 0.0,
                "recommendation": "PROCEED"
            }
        
        # Build simulated graph
        simulated_graph = VetoGraph()
        # Copy nodes and edges
        for node_id, node in graph.nodes.items():
            simulated_graph.add_node(node_id, node.project_name)
        for from_p, to_set in graph.edges.items():
            for to_p in to_set:
                simulated_graph.add_veto(from_p, to_p)
        
        # Add proposed veto
        simulated_graph.add_veto(from_project, to_project)
        
        # Check for cycles
        cycles = simulated_graph.find_cycles()
        
        if cycles:
            return {
                "would_create_cycle": True,
                "cycle_projects": cycles[0],
                "risk_score": 1.0,
                "recommendation": "REJECT_VETO_OR_NEGOTIATE_FIRST",
                "alternative_actions": [
                    "Schedule conflict resolution meeting",
                    "Propose phased implementation",
                    "Seek compromise through architecture review"
                ]
            }
        
        # Check for near-miss (high risk of future deadlock)
        risk_score = simulated_graph.calculate_deadlock_risk()
        
        if risk_score > 0.7:
            return {
                "would_create_cycle": False,
                "risk_score": risk_score,
                "recommendation": "PROCEED_WITH_CAUTION",
                "alternative_actions": [
                    "Document dependency for future review",
                    "Schedule quarterly dependency review"
                ]
            }
        
        return {
            "would_create_cycle": False,
            "risk_score": risk_score,
            "recommendation": "PROCEED"
        }
    
    def score_cycle(self, graph: VetoGraph, cycle: List[str]) -> float:
        """
        Score a cycle based on severity.
        
        Args:
            graph: Veto graph
            cycle: List of projects in the cycle
            
        Returns:
            Severity score (0-1)
        """
        if not cycle:
            return 0.0
        
        # Base score from cycle length (shorter = more severe)
        length_score = 1.0 / len(cycle)
        
        # Veto count in cycle
        veto_count = sum(
            graph.nodes[p].veto_count 
            for p in cycle 
            if p in graph.nodes
        )
        veto_score = min(1.0, veto_count / 10.0)
        
        # Combined score
        return (length_score * 0.5) + (veto_score * 0.5)


# Export components
__all__ = [
    'VetoGraph',
    'VetoNode',
    'VetoGraphAnalyzer'
]
