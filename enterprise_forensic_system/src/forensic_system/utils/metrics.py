"""
Enterprise Forensic System - Metrics and Monitoring
Prometheus metrics integration for system monitoring
"""

from typing import Dict, Optional, Callable, Any
from dataclasses import dataclass, field
from datetime import datetime, timezone
from collections import defaultdict
import time
from functools import wraps

try:
    from prometheus_client import Counter, Gauge, Histogram, Summary, Info, start_http_server
    PROMETHEUS_AVAILABLE = True
except ImportError:
    PROMETHEUS_AVAILABLE = False


@dataclass
class MetricsCollector:
    """Metrics collector with Prometheus integration"""

    enabled: bool = True
    metrics: Dict[str, Any] = field(default_factory=dict)
    _counters: Dict[str, int] = field(default_factory=lambda: defaultdict(int))
    _gauges: Dict[str, float] = field(default_factory=dict)
    _histograms: Dict[str, list] = field(default_factory=lambda: defaultdict(list))

    def __post_init__(self):
        """Initialize Prometheus metrics if available"""
        if PROMETHEUS_AVAILABLE and self.enabled:
            self._init_prometheus_metrics()

    def _init_prometheus_metrics(self) -> None:
        """Initialize Prometheus metrics"""
        # Counters
        self.metrics['tasks_total'] = Counter(
            'forensic_tasks_total',
            'Total number of tasks executed',
            ['task_type', 'status']
        )

        self.metrics['api_requests_total'] = Counter(
            'forensic_api_requests_total',
            'Total number of API requests',
            ['api_name', 'status']
        )

        self.metrics['insights_generated_total'] = Counter(
            'forensic_insights_generated_total',
            'Total number of insights generated',
            ['insight_type']
        )

        self.metrics['errors_total'] = Counter(
            'forensic_errors_total',
            'Total number of errors',
            ['error_type', 'component']
        )

        # Gauges
        self.metrics['active_tasks'] = Gauge(
            'forensic_active_tasks',
            'Number of currently active tasks'
        )

        self.metrics['pending_tasks'] = Gauge(
            'forensic_pending_tasks',
            'Number of pending tasks'
        )

        self.metrics['entities_analyzed'] = Gauge(
            'forensic_entities_analyzed',
            'Number of entities analyzed'
        )

        self.metrics['graph_nodes'] = Gauge(
            'forensic_graph_nodes',
            'Number of nodes in graph',
            ['graph_type']
        )

        self.metrics['graph_edges'] = Gauge(
            'forensic_graph_edges',
            'Number of edges in graph',
            ['graph_type']
        )

        # Histograms
        self.metrics['task_duration'] = Histogram(
            'forensic_task_duration_seconds',
            'Task execution duration in seconds',
            ['task_type']
        )

        self.metrics['api_response_time'] = Histogram(
            'forensic_api_response_time_seconds',
            'API response time in seconds',
            ['api_name']
        )

        self.metrics['analysis_duration'] = Histogram(
            'forensic_analysis_duration_seconds',
            'Analysis execution duration in seconds',
            ['analysis_type']
        )

        # Summary
        self.metrics['data_processed'] = Summary(
            'forensic_data_processed_bytes',
            'Amount of data processed in bytes',
            ['data_type']
        )

        # Info
        self.metrics['system_info'] = Info(
            'forensic_system',
            'System information'
        )

        self.metrics['system_info'].info({
            'version': '2.0.0',
            'name': 'Enterprise Forensic Investigation System'
        })

    def increment_counter(self, metric_name: str, value: int = 1, **labels: str) -> None:
        """Increment a counter metric"""
        if not self.enabled:
            return

        # Local counter
        key = f"{metric_name}:{':'.join(f'{k}={v}' for k, v in labels.items())}"
        self._counters[key] += value

        # Prometheus counter
        if PROMETHEUS_AVAILABLE and metric_name in self.metrics:
            if labels:
                self.metrics[metric_name].labels(**labels).inc(value)
            else:
                self.metrics[metric_name].inc(value)

    def set_gauge(self, metric_name: str, value: float, **labels: str) -> None:
        """Set a gauge metric"""
        if not self.enabled:
            return

        # Local gauge
        key = f"{metric_name}:{':'.join(f'{k}={v}' for k, v in labels.items())}"
        self._gauges[key] = value

        # Prometheus gauge
        if PROMETHEUS_AVAILABLE and metric_name in self.metrics:
            if labels:
                self.metrics[metric_name].labels(**labels).set(value)
            else:
                self.metrics[metric_name].set(value)

    def observe_histogram(self, metric_name: str, value: float, **labels: str) -> None:
        """Observe a histogram metric"""
        if not self.enabled:
            return

        # Local histogram
        key = f"{metric_name}:{':'.join(f'{k}={v}' for k, v in labels.items())}"
        self._histograms[key].append(value)

        # Prometheus histogram
        if PROMETHEUS_AVAILABLE and metric_name in self.metrics:
            if labels:
                self.metrics[metric_name].labels(**labels).observe(value)
            else:
                self.metrics[metric_name].observe(value)

    def record_task_execution(self, task_type: str, status: str, duration: float) -> None:
        """Record task execution metrics"""
        self.increment_counter('tasks_total', task_type=task_type, status=status)
        self.observe_histogram('task_duration', duration, task_type=task_type)

    def record_api_request(self, api_name: str, status: str, response_time: float) -> None:
        """Record API request metrics"""
        self.increment_counter('api_requests_total', api_name=api_name, status=status)
        self.observe_histogram('api_response_time', response_time, api_name=api_name)

    def record_insight_generated(self, insight_type: str) -> None:
        """Record insight generation"""
        self.increment_counter('insights_generated_total', insight_type=insight_type)

    def record_error(self, error_type: str, component: str) -> None:
        """Record error occurrence"""
        self.increment_counter('errors_total', error_type=error_type, component=component)

    def update_active_tasks(self, count: int) -> None:
        """Update active tasks count"""
        self.set_gauge('active_tasks', count)

    def update_pending_tasks(self, count: int) -> None:
        """Update pending tasks count"""
        self.set_gauge('pending_tasks', count)

    def update_graph_stats(self, graph_type: str, nodes: int, edges: int) -> None:
        """Update graph statistics"""
        self.set_gauge('graph_nodes', nodes, graph_type=graph_type)
        self.set_gauge('graph_edges', edges, graph_type=graph_type)

    def get_local_metrics(self) -> Dict[str, Any]:
        """Get local metrics snapshot"""
        return {
            'counters': dict(self._counters),
            'gauges': dict(self._gauges),
            'histograms': {
                key: {
                    'count': len(values),
                    'sum': sum(values),
                    'avg': sum(values) / len(values) if values else 0,
                    'min': min(values) if values else 0,
                    'max': max(values) if values else 0
                }
                for key, values in self._histograms.items()
            },
            'timestamp': datetime.now(timezone.utc).isoformat()
        }


def timed_operation(metric_name: str, labels: Optional[Dict[str, str]] = None):
    """
    Decorator to time function execution and record metrics

    Args:
        metric_name: Name of the metric to record
        labels: Optional labels for the metric

    Example:
        @timed_operation('api_request', {'api': 'uspto'})
        async def fetch_patents():
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                duration = time.time() - start_time

                # Get metrics collector from global state if available
                metrics = kwargs.get('metrics') or globals().get('_metrics_collector')
                if metrics:
                    label_dict = labels or {}
                    metrics.observe_histogram(metric_name, duration, **label_dict)

                return result
            except Exception as e:
                duration = time.time() - start_time
                raise

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time

                # Get metrics collector from global state if available
                metrics = kwargs.get('metrics') or globals().get('_metrics_collector')
                if metrics:
                    label_dict = labels or {}
                    metrics.observe_histogram(metric_name, duration, **label_dict)

                return result
            except Exception as e:
                duration = time.time() - start_time
                raise

        # Return appropriate wrapper based on whether function is async
        import asyncio
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper

    return decorator


def start_metrics_server(port: int = 9090) -> None:
    """
    Start Prometheus metrics HTTP server

    Args:
        port: Port to listen on
    """
    if PROMETHEUS_AVAILABLE:
        start_http_server(port)
        import logging
        logging.info(f"Prometheus metrics server started on port {port}")
    else:
        import logging
        logging.warning("Prometheus client not available. Metrics server not started.")


# Global metrics collector instance
_metrics_collector: Optional[MetricsCollector] = None


def get_metrics_collector() -> MetricsCollector:
    """Get global metrics collector instance"""
    global _metrics_collector

    if _metrics_collector is None:
        _metrics_collector = MetricsCollector()

    return _metrics_collector


def initialize_metrics(enable: bool = True) -> MetricsCollector:
    """Initialize global metrics collector"""
    global _metrics_collector
    _metrics_collector = MetricsCollector(enabled=enable)
    return _metrics_collector
