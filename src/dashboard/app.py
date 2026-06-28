"""Streamlit dashboard for log analytics."""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
import logging

from src.utils.config_loader import ConfigLoader
from src.utils.logger import setup_logging
from src.log_processor import LogProcessor
from src.collectors.file_collector import FileCollector
from src.collectors.docker_collector import DockerCollector

# Configure page
st.set_page_config(
    page_title="Log Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Setup logging
setup_logging(log_level="INFO", log_file="logs/dashboard.log")
logger = logging.getLogger(__name__)

# Custom CSS for dark mode
st.markdown("""
    <style>
    :root {
        color-scheme: dark;
    }
    .metric-card {
        background-color: #1e1e1e;
        padding: 20px;
        border-radius: 5px;
        border-left: 4px solid #00bcd4;
    }
    </style>
    """, unsafe_allow_html=True)


@st.cache_resource
def initialize_processor():
    """Initialize log processor."""
    config = ConfigLoader()
    config.load("config/default_config.yaml")
    
    processor = LogProcessor(max_entries=10000, retention_minutes=60)
    
    # Add file collector if enabled
    if config.get("collectors.files.enabled"):
        file_paths = config.get("collectors.files.paths", [])
        if file_paths:
            collector = FileCollector(file_paths)
            processor.add_collector(collector)
    
    # Add Docker collector if enabled
    if config.get("collectors.docker.enabled"):
        docker_collector = DockerCollector()
        processor.add_collector(docker_collector)
    
    # Start collectors
    processor.start_collectors()
    
    return processor, config


def display_metrics(metrics):
    """Display key metrics."""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Logs", metrics["total_logs"])
    
    with col2:
        st.metric(
            "Logs/Second",
            f"{metrics['logs_per_second']:.2f}",
        )
    
    with col3:
        st.metric(
            "Error Rate",
            f"{metrics['error_rate']:.2f}%",
            delta=None,
            delta_color="inverse" if metrics['error_rate'] > 5 else "normal",
        )
    
    with col4:
        st.metric(
            "Errors",
            metrics["error_count"],
        )
    
    with col5:
        st.metric(
            "Services",
            metrics["unique_services"],
        )


def display_response_time_metrics(metrics):
    """Display response time metrics."""
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_rt = metrics["avg_response_time"]
        st.metric(
            "Avg Response Time",
            f"{avg_rt:.2f}ms" if avg_rt else "N/A",
        )
    
    with col2:
        p95_rt = metrics["p95_response_time"]
        st.metric(
            "P95 Response Time",
            f"{p95_rt:.2f}ms" if p95_rt else "N/A",
        )
    
    with col3:
        p99_rt = metrics["p99_response_time"]
        st.metric(
            "P99 Response Time",
            f"{p99_rt:.2f}ms" if p99_rt else "N/A",
        )
    
    with col4:
        max_rt = metrics["max_response_time"]
        st.metric(
            "Max Response Time",
            f"{max_rt:.2f}ms" if max_rt else "N/A",
        )


def create_severity_distribution_chart(metrics):
    """Create severity distribution pie chart."""
    severities = {
        "Critical": metrics["critical_count"],
        "Error": metrics["error_count"],
        "Warning": metrics["warning_count"],
        "Info": metrics["info_count"],
        "Debug": metrics["debug_count"],
    }
    
    # Remove zero values
    severities = {k: v for k, v in severities.items() if v > 0}
    
    if not severities:
        st.info("No logs to display")
        return
    
    fig = px.pie(
        values=list(severities.values()),
        names=list(severities.keys()),
        title="Log Severity Distribution",
        color_discrete_sequence=["#ff4444", "#ff8844", "#ffcc00", "#00cc88", "#0088cc"],
    )
    st.plotly_chart(fig, use_container_width=True)


def create_service_breakdown_chart(metrics):
    """Create service breakdown bar chart."""
    if not metrics["services"]:
        st.info("No service data")
        return
    
    services = sorted(
        metrics["services"].items(),
        key=lambda x: x[1],
        reverse=True,
    )[:10]
    
    df = pd.DataFrame(services, columns=["Service", "Count"])
    
    fig = px.bar(
        df,
        x="Service",
        y="Count",
        title="Top 10 Services by Log Count",
        color="Count",
        color_continuous_scale="Blues",
    )
    st.plotly_chart(fig, use_container_width=True)


def create_status_code_chart(metrics):
    """Create status code distribution chart."""
    if not metrics["status_codes"]:
        st.info("No status code data")
        return
    
    status_codes = sorted(
        metrics["status_codes"].items(),
        key=lambda x: x[1],
        reverse=True,
    )
    
    df = pd.DataFrame(status_codes, columns=["Status Code", "Count"])
    
    fig = px.bar(
        df,
        x="Status Code",
        y="Count",
        title="HTTP Status Code Distribution",
        color="Count",
        color_continuous_scale="RdYlGn_r",
    )
    st.plotly_chart(fig, use_container_width=True)


def create_top_endpoints_chart(metrics):
    """Create top endpoints chart."""
    if not metrics["top_endpoints"]:
        st.info("No endpoint data")
        return
    
    endpoints = metrics["top_endpoints"][:10]
    df = pd.DataFrame(endpoints, columns=["Endpoint", "Requests"])
    
    fig = px.barh(
        df,
        x="Requests",
        y="Endpoint",
        title="Top 10 Endpoints",
        color="Requests",
        color_continuous_scale="Viridis",
    )
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, use_container_width=True)


def create_top_ips_chart(metrics):
    """Create top IPs chart."""
    if not metrics["top_ips"]:
        st.info("No IP data")
        return
    
    ips = metrics["top_ips"][:10]
    df = pd.DataFrame(ips, columns=["IP Address", "Requests"])
    
    fig = px.barh(
        df,
        x="Requests",
        y="IP Address",
        title="Top 10 IP Addresses",
        color="Requests",
        color_continuous_scale="Plasma",
    )
    fig.update_yaxes(autorange="reversed")
    st.plotly_chart(fig, use_container_width=True)


def display_alerts(processor):
    """Display active alerts."""
    alerts_summary = processor._alert_manager.get_alert_summary()
    
    st.subheader("⚠️ Active Alerts")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Critical", alerts_summary["by_level"]["critical"], delta=None)
    
    with col2:
        st.metric("Error", alerts_summary["by_level"]["error"], delta=None)
    
    with col3:
        st.metric("Warning", alerts_summary["by_level"]["warning"], delta=None)
    
    with col4:
        st.metric("Info", alerts_summary["by_level"]["info"], delta=None)
    
    if alerts_summary["recent"]:
        st.write("Recent Alerts:")
        for alert in alerts_summary["recent"]:
            color = {
                "critical": "🔴",
                "error": "🟠",
                "warning": "🟡",
                "info": "🔵",
            }.get(alert.level.value, "⚪")
            
            st.write(
                f"{color} **{alert.title}**: {alert.message} "
                f"({alert.timestamp.strftime('%H:%M:%S')})"
            )


def display_security_alerts(processor):
    """Display security alerts."""
    st.subheader("🔒 Security Alerts")
    
    security = processor.get_security_events()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Total Threats", security["total_threats"])
    
    with col2:
        st.metric("Active Threats", security["active_threats"])
    
    if security["recent_threats"]:
        st.write("Recent Threats:")
        for threat in security["recent_threats"][-5:]:
            st.warning(f"🔓 {threat.description}")


def main():
    """Main dashboard application."""
    # Sidebar
    st.sidebar.title("⚙️ Dashboard Settings")
    
    # Load configuration
    processor, config = initialize_processor()
    
    refresh_interval = st.sidebar.slider(
        "Refresh Interval (seconds)",
        min_value=1,
        max_value=30,
        value=2,
    )
    
    # Select view
    view = st.sidebar.radio(
        "View",
        [
            "🏠 Overview",
            "📊 Analytics",
            "🔒 Security",
            "📋 Logs",
            "⚠️ Alerts",
            "📤 Export",
        ],
    )
    
    # Main content
    st.title("📊 Real-Time Log Analytics Dashboard")
    
    # Placeholder for auto-refresh
    placeholder = st.empty()
    
    while True:
        with placeholder.container():
            # Process logs
            result = processor.process()
            
            if view == "🏠 Overview":
                st.header("System Overview")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Processing Status", "🟢 Running")
                with col2:
                    st.metric("Last Update", datetime.now().strftime("%H:%M:%S"))
                with col3:
                    st.metric("Processing Result", "✅ Success")
                
                st.divider()
                
                st.subheader("📈 Key Metrics")
                display_metrics(result["metrics"])
                
                st.divider()
                
                st.subheader("⏱️ Response Time Metrics")
                display_response_time_metrics(result["metrics"])
                
                st.divider()
                
                # Charts in columns
                col1, col2 = st.columns(2)
                with col1:
                    create_severity_distribution_chart(result["metrics"])
                with col2:
                    create_service_breakdown_chart(result["metrics"])
                
                col1, col2 = st.columns(2)
                with col1:
                    create_status_code_chart(result["metrics"])
                with col2:
                    create_top_endpoints_chart(result["metrics"])
                
                st.divider()
                display_alerts(processor)
                
            elif view == "📊 Analytics":
                st.header("Detailed Analytics")
                
                analytics = processor.get_analytics()
                
                st.subheader("Summary")
                summary = analytics["summary"]
                for key, value in summary.items():
                    st.write(f"**{key}**: {value}")
                
                st.subheader("Alerts Generated")
                if analytics["alerts"]:
                    for alert in analytics["alerts"]:
                        st.warning(f"⚠️ {alert}")
                else:
                    st.success("✅ No alerts")
                
                st.divider()
                
                col1, col2 = st.columns(2)
                with col1:
                    create_top_ips_chart(result["metrics"])
                with col2:
                    create_top_endpoints_chart(result["metrics"])
                
            elif view == "🔒 Security":
                st.header("Security Analytics")
                
                display_security_alerts(processor)
                
                st.divider()
                
                st.subheader("Threat Detection Rules")
                st.info(
                    """
                    The system detects:
                    - SQL Injection patterns
                    - Cross-Site Scripting (XSS)
                    - Directory Traversal attempts
                    - Command Injection
                    - Brute Force attacks
                    - Suspicious IP activity
                    """
                )
                
            elif view == "📋 Logs":
                st.header("Log Viewer")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    service_filter = st.selectbox(
                        "Filter by Service",
                        ["All"] + list(result["metrics"]["services"].keys()),
                    )
                
                with col2:
                    level_filter = st.selectbox(
                        "Filter by Level",
                        ["All", "CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"],
                    )
                
                with col3:
                    limit = st.slider("Number of logs", 1, 500, 100)
                
                entries = processor.get_entries(
                    service=None if service_filter == "All" else service_filter,
                    level=None if level_filter == "All" else level_filter,
                    limit=limit,
                )
                
                if entries:
                    df = pd.DataFrame([
                        {
                            "Timestamp": e.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
                            "Service": e.service,
                            "Level": e.level,
                            "Message": e.message[:100],
                            "IP": e.ip_address,
                            "Endpoint": e.endpoint,
                            "Status": e.status_code,
                            "Response Time (ms)": e.response_time,
                        }
                        for e in entries
                    ])
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("No logs to display")
                
            elif view == "⚠️ Alerts":
                st.header("Alert Management")
                
                display_alerts(processor)
                st.divider()
                display_security_alerts(processor)
                
            elif view == "📤 Export":
                st.header("Export Logs")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    export_format = st.selectbox("Format", ["JSON", "CSV"])
                
                with col2:
                    service_filter = st.selectbox(
                        "Filter by Service",
                        ["All"] + list(result["metrics"]["services"].keys()),
                    )
                
                with col3:
                    level_filter = st.selectbox(
                        "Filter by Level",
                        ["All", "CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"],
                    )
                
                if st.button("Export"):
                    exported = processor.export_logs(
                        format=export_format.lower(),
                        service=None if service_filter == "All" else service_filter,
                        level=None if level_filter == "All" else level_filter,
                    )
                    
                    st.download_button(
                        label=f"Download {export_format}",
                        data=exported,
                        file_name=f"logs_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{export_format.lower()}",
                        mime=f"application/{export_format.lower()}",
                    )
        
        # Refresh
        time.sleep(refresh_interval)


if __name__ == "__main__":
    main()
