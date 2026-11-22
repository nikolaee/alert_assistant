from flask import Flask, jsonify, request

app = Flask(__name__)

alerts_parsed = set()


@app.route("/webhook", methods=["POST"])
def receive_data():
    data = request.get_json(silent=True)
    alerts_verdicts = dict()

    if not data:
        return jsonify({"error": "No json data recieved"}), 400

    alerts = data.get("alerts")
    if not isinstance(alerts, list):
        return jsonify({"error": "No alerts in received data! Check JSON schema"}), 400

    for a in alerts:
        if not isinstance(a, dict):
            continue
        fp = a.get("fingerprint")
        # fingerprints.add(fp) if fp else print("Не найден фингерпринт!"
        stat = a.get("status")
        if stat == "resolved":
            alerts_parsed.discard(fp)
            print(f"Resolved alert: {fp} deleting... ")
            continue
        if fp in alerts_parsed:
            print("Duplicated fingerprints. Ignoring ...")

            continue

        name = (a.get("labels") or {}).get("alertname")
        if not (name):
            print("Alertname hadn`t fetched: Ignoring ...")
            continue
        data = {"status": stat, "alertname": name}

        alerts_parsed.add(fp)
        print(f"Добавлен алерт: \nfingerprint:{fp}, \nstatus:{stat}")

        if (
            "ssh" not in name.lower()
            or (a.get("labels") or {}).get("severity") != "critical"
        ):
            alerts_verdicts[fp] = "likely_false-positive"
        else:
            alerts_verdicts[fp] = "needs_investigation"

    return jsonify(alerts_verdicts), 200
