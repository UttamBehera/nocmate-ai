
from typing import Any


def diagnose_incident(
    title: str,
    severity: str,
    affected_system: str,
    symptoms: list[str],
) -> dict[str, Any]:
    """Return conservative, rule-based incident troubleshooting guidance."""

    incident_text = f"{title} {' '.join(symptoms)}".lower()

    checks: list[str]
    possible_causes: list[str]

    if any(word in incident_text for word in ("disk", "raid", "storage")):
        possible_causes = [
            "Disk or storage-path failure",
            "RAID degradation or storage-controller alert",
        ]
        checks = [
            "Review the storage-controller and disk health status.",
            "Check RAID state and recent hardware alerts.",
            "Preserve logs and confirm backup status before any recovery action.",
            "Do not initialize, clear, rebuild, or replace disks without an approved procedure.",
        ]

    elif any(word in incident_text for word in ("network", "packet loss", "connectivity")):
        possible_causes = [
            "Network path or interface issue",
            "Switch, firewall, routing, or upstream connectivity issue",
        ]
        checks = [
            "Check interface status, link errors, and recent network alerts.",
            "Compare reachability from the affected host and a known-good host.",
            "Review recent switch, firewall, and routing changes.",
            "Do not change firewall or routing rules without authorization.",
        ]

    elif any(word in incident_text for word in ("memory", "ram", "out of memory", "oom")):
        possible_causes = [
            "Memory pressure or a process consuming excessive memory",
            "Memory-related system or application fault",
        ]
        checks = [
            "Review memory utilization and available system memory.",
            "Identify high-memory processes and inspect system logs.",
            "Check for recent workload changes or out-of-memory events.",
            "Do not terminate critical processes without impact assessment and approval.",
        ]

    elif any(word in incident_text for word in ("cpu", "load average", "high load")):
        possible_causes = [
            "CPU saturation or unusually high workload",
            "A process or service consuming excessive CPU",
        ]
        checks = [
            "Review CPU utilization, load average, and top processes.",
            "Check application and operating-system logs for recent errors.",
            "Compare the current load with normal operating levels.",
            "Avoid restarting services before identifying the likely impact.",
        ]

    else:
        possible_causes = [
            "Insufficient evidence to identify a specific root cause",
        ]
        checks = [
            "Record the exact alert, timestamp, affected host, and recent changes.",
            "Review monitoring data and relevant system or application logs.",
            "Compare the affected system with a known-good system.",
            "Escalate according to the severity and the approved runbook.",
        ]

    escalation = (
        "Escalate immediately through the approved incident process."
        if severity == "critical"
        else "Follow the team's incident severity and escalation policy."
    )

    return {
        "incident": {
            "title": title,
            "severity": severity,
            "affected_system": affected_system,
        },
        "assessment": "Initial hypotheses only; root cause is unconfirmed.",
        "possible_causes": possible_causes,
        "recommended_checks": checks,
        "escalation": escalation,
        "automation_performed": False,
    }
