import pydantic

from app.models import Alert, EnrichedAlert, WebhookPayload


def get_severity(alert: Alert, payload: WebhookPayload) -> str | None:
    if sev := alert.labels.get("severity"):
        if isinstance(sev, str):
            return sev
        else:
            return None
    common = getattr(payload, "commonLabels", None) or {}
    if isinstance(common, dict):
        if sev := common.get("severity"):
            return sev
    title = getattr(payload, "title", "") or ""

    if "critical" in title.lower():
        return "critical"

    return None


def get_alertname(alert: Alert) -> str | None:
    return alert.labels.get("alertname")


def get_description(alert: Alert) -> str | None:
    return alert.annotations.get("description")


def get_instance(alert: Alert) -> str | None:
    return alert.labels.get("instance")


# ///PLACEHOLDERS ON QUESTION
def get_source_ip(alert: Alert) -> str | None:

    return alert.labels.get("source_ip")


def get_user(alert: Alert) -> str | None:
    return alert.labels.get("user")


def get_mitre(alert: Alert) -> str | None:
    return alert.labels.get("mitre_tactic")


def get_environment(alert: Alert) -> str | None:
    return alert.labels.get("environment")


# ///PLACEHOLDERS ON QUESTION


def build_enriched(alert: Alert, payload: WebhookPayload) -> EnrichedAlert | None:
    alertname = get_alertname(alert)
    severity = get_severity(alert, payload)
    instance = get_instance(alert)
    description = get_description(alert)
    source_ip = get_source_ip(alert)
    mitre_tactic = get_mitre(alert)
    environment = get_environment(alert)
    user = get_user(alert)
    try:
        enrichedAlert = EnrichedAlert(
            alertname=alertname,
            severity=severity,
            instance=instance,
            description=description,
            source_ip=source_ip,
            mitre_tactic=mitre_tactic,
            user=user,
            environment=environment,
        )
    except pydantic.ValidationError:
        return None
    return enrichedAlert
