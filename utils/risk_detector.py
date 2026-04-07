def analyze_metadata_risk(metadata):
    risks = []
    risk_score = 0

    if not metadata:
        return {
            "status": "Safe 🟢",
            "risks": [],
            "score": 0
        }

    # Exact GPS coordinates
    if "Latitude" in metadata and "Longitude" in metadata:
        risks.append("Exact GPS coordinates exposed (high risk)")
        risk_score += 70

    # Suspicious keywords (PDF phishing indicator)
    if "Suspicious Keywords" in metadata:
        risks.append(
            "Suspicious keywords detected: " +
            ", ".join(metadata["Suspicious Keywords"])
        )
        risk_score += 40


    # Author identity exposure
    if "Author" in metadata or "/Author" in metadata:
        author = metadata.get("Author") or metadata.get("/Author")
        if author and "anonymous" not in str(author).lower():
            risks.append("Author identity exposed")
            risk_score += 30

    # Embedded links (possible phishing)
    if "Links Found" in metadata:
        risks.append("PDF contains embedded links (possible phishing)")
        risk_score += 30


    # Device / software info
    if "Software" in metadata or "Producer" in metadata or "/Producer" in metadata:
        risks.append("Device/Software information exposed")
        risk_score += 10

    # Timeline metadata
    if "CreationDate" in metadata or "ModDate" in metadata:
        risks.append("Document timeline metadata exposed")
        risk_score += 10

    # Large hidden text (possible embedded content)
    if metadata.get("Extracted Text Length", 0) > 5000:
        risks.append("Large hidden/extracted text detected")
        risk_score += 20


    # Obfuscated GPS (not real location)
    if "GPSInfo" in metadata and not ("Latitude" in metadata and "Longitude" in metadata):
        risks.append("Non-standard GPS metadata detected (likely edited / low risk)")
        risk_score += 5

    # 🔗 URLs detected
    if "URLs Found" in metadata:
        risks.append(f"{len(metadata['URLs Found'])} URL(s) detected inside document")
    risk_score += 20

    # =========================
    # 🎯 FINAL STATUS
    # =========================

    if risk_score >= 70:
        status = "High Risk 🔴"
    elif risk_score >= 30:
        status = "Moderate Risk 🟠"
    elif risk_score > 0:
        status = "Low Risk 🟡"
    else:
        status = "Safe 🟢"

    return {
        "status": status,
        "risks": risks,
        "score": risk_score
    }