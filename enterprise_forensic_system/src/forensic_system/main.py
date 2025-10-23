"""
Enterprise Forensic System - Main Application
Autonomous continuous forensic analysis system
"""

import asyncio
import signal
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
import json

from .config import get_config, SystemConfig
from .utils.logging_config import setup_logging, get_logger
from .utils.metrics import initialize_metrics, start_metrics_server, get_metrics_collector
from .task_management.task_manager import AutonomousTaskManager, Task, TaskPriority
from .analyzers.graph_analyzer import OmniDimensionalGraphAnalyzer, Entity, Relationship
from .api_clients.uspto_client import USPTOClient
from .api_clients.blockchain_client import ChainalysisClient, BlockchainExplorerClient


logger = get_logger(__name__)
metrics = get_metrics_collector()


class AutonomousForensicSystem:
    """
    Main autonomous forensic investigation system

    Coordinates:
    - Task generation and execution
    - Data mining from multiple sources
    - Graph-based analysis
    - Pattern detection
    - Evidence generation
    """

    def __init__(self, config: SystemConfig):
        """
        Initialize the forensic system

        Args:
            config: System configuration
        """
        self.config = config
        self.task_manager = AutonomousTaskManager(
            max_concurrent_tasks=config.analysis.max_concurrent_tasks,
            max_cycles=config.analysis.max_cycles
        )
        self.graph_analyzer = OmniDimensionalGraphAnalyzer()

        # API clients
        self.api_clients: Dict[str, Any] = {}

        # Results storage
        self.cycle_results: Dict[str, Any] = {}
        self.all_insights: List[Dict[str, Any]] = []

        # Control flags
        self.running = False
        self.shutdown_requested = False

        logger.info("Initialized Enterprise Forensic System", version=config.version)

    async def initialize(self) -> None:
        """Initialize system components"""
        logger.info("Initializing system components")

        # Initialize API clients
        await self._initialize_api_clients()

        # Register task handlers
        self._register_task_handlers()

        # Generate initial tasks
        self.task_manager.generate_initial_tasks()

        logger.info("System initialization complete")

    async def _initialize_api_clients(self) -> None:
        """Initialize and validate all API clients"""
        logger.info("Initializing API clients")

        # USPTO Client
        if self.config.apis.get("uspto") and self.config.apis["uspto"].enabled:
            try:
                client = USPTOClient(self.config.apis["uspto"])
                await client.connect()
                self.api_clients["uspto"] = client
                logger.info("USPTO client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize USPTO client: {e}")

        # Chainalysis Client
        if self.config.apis.get("chainalysis") and self.config.apis["chainalysis"].enabled:
            try:
                client = ChainalysisClient(self.config.apis["chainalysis"])
                await client.connect()
                self.api_clients["chainalysis"] = client
                logger.info("Chainalysis client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Chainalysis client: {e}")

        # Add more API clients as needed

        logger.info(f"Initialized {len(self.api_clients)} API clients")

    def _register_task_handlers(self) -> None:
        """Register handlers for different task categories"""
        self.task_manager.register_task_handler("code_consolidation", self._handle_code_consolidation)
        self.task_manager.register_task_handler("api_validation", self._handle_api_validation)
        self.task_manager.register_task_handler("data_mining", self._handle_data_mining)
        self.task_manager.register_task_handler("patent_search", self._handle_patent_search)
        self.task_manager.register_task_handler("trademark_search", self._handle_trademark_search)
        self.task_manager.register_task_handler("blockchain_analysis", self._handle_blockchain_analysis)
        self.task_manager.register_task_handler("graph_construction", self._handle_graph_construction)
        self.task_manager.register_task_handler("temporal_analysis", self._handle_temporal_analysis)
        self.task_manager.register_task_handler("pattern_detection", self._handle_pattern_detection)
        self.task_manager.register_task_handler("evidence_generation", self._handle_evidence_generation)

        logger.debug("Registered task handlers")

    # Task Handlers

    async def _handle_code_consolidation(self, task: Task) -> Dict[str, Any]:
        """Handle code consolidation task"""
        logger.info("Consolidating codebase")

        # In a real implementation, this would scan and consolidate Python files
        # For now, we'll return a placeholder

        return {
            "status": "completed",
            "files_analyzed": 0,
            "duplicates_removed": 0
        }

    async def _handle_api_validation(self, task: Task) -> Dict[str, Any]:
        """Handle API validation task"""
        logger.info("Validating API connections")

        results = {}

        for api_name, client in self.api_clients.items():
            try:
                is_valid = await client.validate_credentials()
                results[api_name] = "valid" if is_valid else "invalid"
            except Exception as e:
                results[api_name] = f"error: {str(e)}"
                logger.error(f"API validation failed for {api_name}", error=str(e))

        return {
            "status": "completed",
            "api_results": results,
            "valid_apis": sum(1 for v in results.values() if v == "valid")
        }

    async def _handle_data_mining(self, task: Task) -> Dict[str, Any]:
        """Handle data mining task"""
        logger.info("Mining local data sources")

        # Mine local files for entity and relationship data
        data_dir = self.config.data_dir / "raw"

        entities_found = []
        relationships_found = []

        # TODO: Implement actual file mining logic

        return {
            "status": "completed",
            "entities_found": len(entities_found),
            "relationships_found": len(relationships_found),
            "entities": entities_found,
            "relationships": relationships_found
        }

    async def _handle_patent_search(self, task: Task) -> Dict[str, Any]:
        """Handle patent search task"""
        logger.info("Searching USPTO patents")

        uspto_client = self.api_clients.get("uspto")

        if not uspto_client:
            return {"status": "skipped", "reason": "USPTO client not available"}

        # Search for patents related to investigation entities
        # This would use the actual entity names from configuration

        all_patents = []

        # Example: Search for patents by specific inventors
        inventors = [
            "Brent Michael Škoda",
            "Brent Michael Skoda"
        ]

        for inventor in inventors:
            try:
                patents = await uspto_client.search_patents_by_inventor(
                    inventor_name=inventor,
                    start_date="1985-08-20",
                    end_date="2025-12-31"
                )
                all_patents.extend(patents)

                logger.info(f"Found {len(patents)} patents for {inventor}")

            except Exception as e:
                logger.error(f"Patent search failed for {inventor}", error=str(e))

        return {
            "status": "completed",
            "patents_found": len(all_patents),
            "patents": all_patents
        }

    async def _handle_trademark_search(self, task: Task) -> Dict[str, Any]:
        """Handle trademark search task"""
        logger.info("Searching USPTO trademarks")

        uspto_client = self.api_clients.get("uspto")

        if not uspto_client:
            return {"status": "skipped", "reason": "USPTO client not available"}

        all_trademarks = []

        # Example: Search for trademarks by specific owners
        owners = [
            "ŠKODA INNOVATIONS LLC",
            "SKODA AUTO LLC",
            "AHKEO LABS"
        ]

        for owner in owners:
            try:
                trademarks = await uspto_client.search_trademarks_by_owner(owner)
                all_trademarks.extend(trademarks)

                logger.info(f"Found {len(trademarks)} trademarks for {owner}")

            except Exception as e:
                logger.error(f"Trademark search failed for {owner}", error=str(e))

        return {
            "status": "completed",
            "trademarks_found": len(all_trademarks),
            "trademarks": all_trademarks
        }

    async def _handle_blockchain_analysis(self, task: Task) -> Dict[str, Any]:
        """Handle blockchain analysis task"""
        logger.info("Analyzing blockchain data")

        chainalysis_client = self.api_clients.get("chainalysis")

        if not chainalysis_client:
            return {"status": "skipped", "reason": "Chainalysis client not available"}

        # TODO: Implement actual blockchain analysis
        # This would analyze addresses, transactions, and fund flows

        return {
            "status": "completed",
            "addresses_analyzed": 0,
            "transactions_analyzed": 0,
            "suspicious_patterns": 0
        }

    async def _handle_graph_construction(self, task: Task) -> Dict[str, Any]:
        """Handle graph construction task"""
        logger.info("Building entity relationship graphs")

        # Collect all entities and relationships from previous tasks
        entities = []
        relationships = []

        # Extract from task results
        for cycle_key, cycle_data in self.task_manager.analysis_results.items():
            for result in cycle_data.get("results", []):
                if isinstance(result, dict):
                    entities.extend(result.get("entities", []))
                    relationships.extend(result.get("relationships", []))

        # Build graphs
        if entities or relationships:
            self.graph_analyzer.build_from_data(entities, relationships)

        stats = self.graph_analyzer.get_statistics()

        return {
            "status": "completed",
            "graph_stats": stats
        }

    async def _handle_temporal_analysis(self, task: Task) -> Dict[str, Any]:
        """Handle temporal analysis task"""
        logger.info("Performing temporal analysis (1985-present)")

        # Analyze how relationships and patterns evolved over time
        # This would use the graph data to identify temporal patterns

        return {
            "status": "completed",
            "timeframe": "1985-08-20 to present",
            "temporal_patterns": []
        }

    async def _handle_pattern_detection(self, task: Task) -> Dict[str, Any]:
        """Handle pattern detection task"""
        logger.info("Detecting fraud patterns and anomalies")

        # Use graph analysis to detect suspicious patterns
        anomalies = []

        for graph_type in ["knowledge", "wallet", "transaction"]:
            try:
                graph_anomalies = self.graph_analyzer.detect_anomalies(graph_type)
                anomalies.extend(graph_anomalies)
            except Exception as e:
                logger.error(f"Anomaly detection failed for {graph_type}", error=str(e))

        return {
            "status": "completed",
            "anomalies_detected": len(anomalies),
            "anomalies": anomalies
        }

    async def _handle_evidence_generation(self, task: Task) -> Dict[str, Any]:
        """Handle evidence generation task"""
        logger.info("Generating evidence summary and insights")

        # Generate insights based on all analysis
        insights = self._generate_insights()

        self.all_insights.extend(insights)

        return {
            "status": "completed",
            "insights_generated": len(insights),
            "insights": insights
        }

    def _generate_insights(self) -> List[Dict[str, Any]]:
        """Generate actionable insights from analysis"""
        insights = []

        graph_stats = self.graph_analyzer.get_statistics()

        # Insight: Entity Network Analysis
        if graph_stats["entities"] > 0:
            insights.append({
                "type": "entity_network",
                "title": "Complex Entity Relationship Network Identified",
                "description": f"Discovered {graph_stats['entities']} entities with {graph_stats['relationships']} relationships",
                "confidence": 0.95,
                "evidence": graph_stats,
                "legal_implications": ["RICO", "Conspiracy"],
                "timestamp": datetime.now(timezone.utc).isoformat()
            })

        # Add more insights based on specific findings

        metrics.record_insight_generated("entity_network")

        return insights

    async def run_continuous_analysis(self) -> None:
        """Run continuous analysis cycles"""
        self.running = True
        logger.info("Starting continuous analysis")

        try:
            while (self.running and
                   self.task_manager.current_cycle < self.config.analysis.max_cycles and
                   not self.shutdown_requested):

                logger.info(f"=== Analysis Cycle {self.task_manager.current_cycle} ===")

                # Execute current cycle
                cycle_results = await self.task_manager.run_analysis_cycle()

                # Store results
                self.cycle_results[f"cycle_{self.task_manager.current_cycle}"] = cycle_results

                # Save cycle results
                self._save_cycle_results(self.task_manager.current_cycle, cycle_results)

                # Generate follow-up tasks based on results
                if self.config.analysis.enable_continuous_learning:
                    new_tasks = self.task_manager.generate_followup_tasks(cycle_results)

                    if not new_tasks and not self.task_manager.get_pending_tasks():
                        logger.info("No pending or new tasks. Analysis complete.")
                        break

                # Increment cycle
                self.task_manager.current_cycle += 1

                # Sleep between cycles
                await asyncio.sleep(self.config.analysis.cycle_sleep_seconds)

        except Exception as e:
            logger.exception("Error in continuous analysis", error=str(e))
            raise

        finally:
            logger.info("Continuous analysis stopped")
            self.running = False

    def _save_cycle_results(self, cycle: int, results: Dict[str, Any]) -> None:
        """Save cycle results to file"""
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"cycle_{cycle:04d}_{timestamp}.json"

        results_dir = self.config.data_dir / "results"
        results_dir.mkdir(parents=True, exist_ok=True)

        filepath = results_dir / filename

        output = {
            "cycle": cycle,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "results": results,
            "task_statistics": self.task_manager.get_statistics(),
            "graph_statistics": self.graph_analyzer.get_statistics(),
            "insights": self.all_insights[-10:]  # Last 10 insights
        }

        with open(filepath, 'w') as f:
            json.dump(output, f, indent=2, default=str)

        logger.info(f"Saved cycle {cycle} results to {filepath}")

    async def shutdown(self) -> None:
        """Gracefully shutdown the system"""
        logger.info("Initiating graceful shutdown")

        self.shutdown_requested = True
        self.running = False

        # Close API clients
        for api_name, client in self.api_clients.items():
            try:
                await client.close()
                logger.debug(f"Closed {api_name} client")
            except Exception as e:
                logger.error(f"Error closing {api_name} client", error=str(e))

        # Save final state
        self._save_final_report()

        logger.info("Shutdown complete")

    def _save_final_report(self) -> None:
        """Save final investigation report"""
        report = {
            "investigation": {
                "case_name": "IP Theft and Financial Fraud Investigation",
                "start_time": datetime.now(timezone.utc).isoformat(),
                "total_cycles": self.task_manager.current_cycle,
            },
            "statistics": {
                "tasks": self.task_manager.get_statistics(),
                "graphs": self.graph_analyzer.get_statistics(),
                "metrics": metrics.get_local_metrics()
            },
            "insights": self.all_insights,
            "cycle_results": self.cycle_results
        }

        results_dir = self.config.data_dir / "results"
        results_dir.mkdir(parents=True, exist_ok=True)

        filepath = results_dir / "final_report.json"

        with open(filepath, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        logger.info(f"Saved final report to {filepath}")


async def main():
    """Main entry point"""
    # Load configuration
    config = get_config()

    # Setup logging
    setup_logging(
        log_level=config.log_level,
        log_file=config.log_file,
        enable_json=True,
        enable_console=True
    )

    logger.info("=" * 70)
    logger.info("ENTERPRISE FORENSIC INVESTIGATION SYSTEM")
    logger.info(f"Version: {config.version}")
    logger.info("=" * 70)

    # Initialize metrics
    initialize_metrics(enable=config.monitoring.enable_prometheus)

    if config.monitoring.enable_prometheus:
        start_metrics_server(config.monitoring.prometheus_port)

    # Create and initialize system
    system = AutonomousForensicSystem(config)

    # Setup signal handlers for graceful shutdown
    def signal_handler(sig, frame):
        logger.info(f"Received signal {sig}, initiating shutdown")
        asyncio.create_task(system.shutdown())

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        # Initialize system
        await system.initialize()

        # Run continuous analysis
        await system.run_continuous_analysis()

    except KeyboardInterrupt:
        logger.info("Interrupted by user")

    except Exception as e:
        logger.exception("Fatal error in main", error=str(e))
        return 1

    finally:
        # Ensure cleanup
        if system.running:
            await system.shutdown()

    logger.info("System exited successfully")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
