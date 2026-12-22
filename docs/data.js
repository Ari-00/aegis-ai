const reviews = {
  "Northstar Master Agreement": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 60 days. Difference 30 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Northstar \u2022 Customer records must be erased within 60 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Ambiguous",
      "reason": "Check the scope, exception or missing threshold.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Northstar \u2022 Report security incidents promptly after discovery."
      },
      "likelihood": 2,
      "impact": 5,
      "score": 10,
      "remediation": "Request a precise definition and applicable exceptions."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Missing requirement",
      "reason": "No matching clause located.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": null,
      "likelihood": 3,
      "impact": 4,
      "score": 12,
      "remediation": "Check for equivalent wording before adding the reference clause."
    },
    {
      "category": "Audit rights",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 3,
        "text": "Northstar \u2022 The customer may not audit our operations annually."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 4,
        "text": "Northstar \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 5,
        "text": "Northstar \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 48 hours. Difference 24 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 6,
        "text": "Northstar \u2022 Complete a backup every 48 hours."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 5 years. Difference 0 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 7,
        "text": "Northstar \u2022 Confidentiality obligations survive for 5 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Consistent",
      "reason": "Reference 4 hours, target 4 hours. Difference 0 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 8,
        "text": "Northstar \u2022 Restore service within 4 hours of outage."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 9,
        "text": "Northstar \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Meridian Data Processing Addendum": [
    {
      "category": "Data retention",
      "classification": "Consistent",
      "reason": "Reference 30 days, target 30 days. Difference 0 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Meridian \u2022 Customer records may be retained for up to 30 days after termination."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Meridian \u2022 Report security incidents within 24 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Meridian \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Meridian \u2022 The customer may audit our operations annually."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Meridian \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Meridian \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Meridian \u2022 Complete a backup every 24 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 5 years. Difference 0 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Meridian \u2022 Confidentiality obligations survive for 5 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Ambiguous",
      "reason": "Check the scope, exception or missing threshold.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Meridian \u2022 Restore service within 8 hours of outage. Except during scheduled maintenance."
      },
      "likelihood": 2,
      "impact": 3,
      "score": 6,
      "remediation": "Request a precise definition and applicable exceptions."
    },
    {
      "category": "Data deletion",
      "classification": "Potential conflict",
      "reason": "Reference 10 days, target 30 days. Difference 20 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Meridian \u2022 Delete user profiles within 30 days of request."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    }
  ],
  "Cobalt Service Schedule": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 60 days. Difference 30 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Cobalt \u2022 Customer records may be retained for up to 60 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Cobalt \u2022 Report security incidents within 12 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Cobalt \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Cobalt \u2022 The customer may audit our operations annually."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data residency",
      "classification": "Potential conflict",
      "reason": "Reference value india, target value germany.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Cobalt \u2022 Data residency is limited to Germany."
      },
      "likelihood": 5,
      "impact": 4,
      "score": 20,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Cobalt \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Cobalt \u2022 Complete a backup every 12 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 7 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Cobalt \u2022 Confidentiality obligations survive for 7 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Consistent",
      "reason": "Reference 4 hours, target 2 hours. Difference 2 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Cobalt \u2022 Restore service within 2 hours of outage."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Cobalt \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Finch Vendor Agreement": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 60 days. Difference 30 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Finch \u2022 Customer records must be erased within 60 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Finch \u2022 Report security incidents within 12 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Finch \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Finch \u2022 The customer may audit our operations annually."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Finch \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Finch \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Finch \u2022 Complete a backup every 24 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 5 years. Difference 0 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Finch \u2022 Confidentiality obligations survive for 5 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Potential conflict",
      "reason": "Reference 4 hours, target 8 hours. Difference 4 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Finch \u2022 Restore service within 8 hours of outage."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Finch \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Arcwell Master Agreement": [
    {
      "category": "Data retention",
      "classification": "Consistent",
      "reason": "Reference 30 days, target 30 days. Difference 0 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Arcwell \u2022 Customer records may be retained for up to 30 days after termination."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Arcwell \u2022 Report security incidents within 12 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Arcwell \u2022 Subcontractors need not obtain prior written approval."
      },
      "likelihood": 5,
      "impact": 4,
      "score": 20,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Audit rights",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Arcwell \u2022 The customer may not audit our operations annually."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data residency",
      "classification": "Potential conflict",
      "reason": "Reference value india, target value germany.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Arcwell \u2022 Data residency is limited to Germany."
      },
      "likelihood": 5,
      "impact": 4,
      "score": 20,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Access control",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Arcwell \u2022 Multi-factor authentication is optional for administrator access."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Backup recovery",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 48 hours. Difference 24 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Arcwell \u2022 Complete a backup every 48 hours."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Confidentiality",
      "classification": "Potential conflict",
      "reason": "Reference 5 years, target 3 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Arcwell \u2022 Confidentiality obligations survive for 3 years after termination."
      },
      "likelihood": 5,
      "impact": 2,
      "score": 10,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Service restoration",
      "classification": "Consistent",
      "reason": "Reference 4 hours, target 2 hours. Difference 2 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Arcwell \u2022 Restore service within 2 hours of outage."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Arcwell \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Sequoia Data Processing Addendum": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 90 days. Difference 60 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Sequoia \u2022 Customer records may be retained for up to 90 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 72 hours. Difference 48 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Sequoia \u2022 Report security incidents within 72 hours of discovery."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Missing requirement",
      "reason": "No matching clause located.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": null,
      "likelihood": 3,
      "impact": 4,
      "score": 12,
      "remediation": "Check for equivalent wording before adding the reference clause."
    },
    {
      "category": "Audit rights",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 3,
        "text": "Sequoia \u2022 The customer may audit our operations annually."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data residency",
      "classification": "Potential conflict",
      "reason": "Reference value india, target value germany.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 4,
        "text": "Sequoia \u2022 Data residency is limited to Germany."
      },
      "likelihood": 5,
      "impact": 4,
      "score": 20,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 5,
        "text": "Sequoia \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 48 hours. Difference 24 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 6,
        "text": "Sequoia \u2022 Complete a backup every 48 hours."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 5 years. Difference 0 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 7,
        "text": "Sequoia \u2022 Confidentiality obligations survive for 5 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Ambiguous",
      "reason": "Check the scope, exception or missing threshold.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 8,
        "text": "Sequoia \u2022 Restore service within 4 hours of outage. Except during scheduled maintenance."
      },
      "likelihood": 2,
      "impact": 3,
      "score": 6,
      "remediation": "Request a precise definition and applicable exceptions."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 9,
        "text": "Sequoia \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Lumen Service Schedule": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 60 days. Difference 30 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Lumen \u2022 Customer records must be erased within 60 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 72 hours. Difference 48 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Lumen \u2022 Report security incidents within 72 hours of discovery."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Lumen \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Lumen \u2022 The customer may audit our operations annually."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data residency",
      "classification": "Potential conflict",
      "reason": "Reference value india, target value germany.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Lumen \u2022 Data residency is limited to Germany."
      },
      "likelihood": 5,
      "impact": 4,
      "score": 20,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Lumen \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Lumen \u2022 Complete a backup every 24 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Potential conflict",
      "reason": "Reference 5 years, target 3 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Lumen \u2022 Confidentiality obligations survive for 3 years after termination."
      },
      "likelihood": 5,
      "impact": 2,
      "score": 10,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Service restoration",
      "classification": "Consistent",
      "reason": "Reference 4 hours, target 4 hours. Difference 0 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Lumen \u2022 Restore service within 4 hours of outage."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Lumen \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Juniper Vendor Agreement": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 180 days. Difference 150 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Juniper \u2022 Customer records may be retained for up to 180 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Ambiguous",
      "reason": "Check the scope, exception or missing threshold.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Juniper \u2022 Report security incidents promptly after discovery."
      },
      "likelihood": 2,
      "impact": 5,
      "score": 10,
      "remediation": "Request a precise definition and applicable exceptions."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Juniper \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Juniper \u2022 The customer may audit our operations annually."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Juniper \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Juniper \u2022 Multi-factor authentication is optional for administrator access."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Backup recovery",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 48 hours. Difference 24 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Juniper \u2022 Complete a backup every 48 hours."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 7 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Juniper \u2022 Confidentiality obligations survive for 7 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Potential conflict",
      "reason": "Reference 4 hours, target 8 hours. Difference 4 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Juniper \u2022 Restore service within 8 hours of outage."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data deletion",
      "classification": "Potential conflict",
      "reason": "Reference 10 days, target 30 days. Difference 20 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Juniper \u2022 Delete user profiles within 30 days of request."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    }
  ],
  "Vela Master Agreement": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 180 days. Difference 150 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Vela \u2022 Customer records may be retained for up to 180 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Vela \u2022 Report security incidents within 12 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Vela \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Vela \u2022 The customer may not audit our operations annually."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Vela \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Vela \u2022 Multi-factor authentication is optional for administrator access."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Vela \u2022 Complete a backup every 24 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 7 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Vela \u2022 Confidentiality obligations survive for 7 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Consistent",
      "reason": "Reference 4 hours, target 2 hours. Difference 2 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Vela \u2022 Restore service within 2 hours of outage."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data deletion",
      "classification": "Potential conflict",
      "reason": "Reference 10 days, target 30 days. Difference 20 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Vela \u2022 Delete user profiles within 30 days of request."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    }
  ],
  "Harbor Data Processing Addendum": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 90 days. Difference 60 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Harbor \u2022 Customer records must be erased within 90 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 72 hours. Difference 48 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Harbor \u2022 Report security incidents within 72 hours of discovery."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Harbor \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Harbor \u2022 The customer may not audit our operations annually."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Harbor \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Harbor \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Harbor \u2022 Complete a backup every 24 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 7 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Harbor \u2022 Confidentiality obligations survive for 7 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Ambiguous",
      "reason": "Check the scope, exception or missing threshold.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Harbor \u2022 Restore service within 2 hours of outage. Except during scheduled maintenance."
      },
      "likelihood": 2,
      "impact": 3,
      "score": 6,
      "remediation": "Request a precise definition and applicable exceptions."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Harbor \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Atlas Service Schedule": [
    {
      "category": "Data retention",
      "classification": "Consistent",
      "reason": "Reference 30 days, target 30 days. Difference 0 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Atlas \u2022 Customer records may be retained for up to 30 days after termination."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Atlas \u2022 Report security incidents within 12 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Missing requirement",
      "reason": "No matching clause located.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": null,
      "likelihood": 3,
      "impact": 4,
      "score": 12,
      "remediation": "Check for equivalent wording before adding the reference clause."
    },
    {
      "category": "Audit rights",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 3,
        "text": "Atlas \u2022 The customer may audit our operations annually."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data residency",
      "classification": "Potential conflict",
      "reason": "Reference value india, target value germany.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 4,
        "text": "Atlas \u2022 Data residency is limited to Germany."
      },
      "likelihood": 5,
      "impact": 4,
      "score": 20,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 5,
        "text": "Atlas \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 6,
        "text": "Atlas \u2022 Complete a backup every 24 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 7 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 7,
        "text": "Atlas \u2022 Confidentiality obligations survive for 7 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Consistent",
      "reason": "Reference 4 hours, target 2 hours. Difference 2 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 8,
        "text": "Atlas \u2022 Restore service within 2 hours of outage."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 9,
        "text": "Atlas \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Pinecrest Vendor Agreement": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 60 days. Difference 30 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Pinecrest \u2022 Customer records may be retained for up to 60 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Pinecrest \u2022 Report security incidents within 12 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Pinecrest \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Pinecrest \u2022 The customer may not audit our operations annually."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Pinecrest \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Pinecrest \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 48 hours. Difference 24 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Pinecrest \u2022 Complete a backup every 48 hours."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 5 years. Difference 0 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Pinecrest \u2022 Confidentiality obligations survive for 5 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Consistent",
      "reason": "Reference 4 hours, target 2 hours. Difference 2 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Pinecrest \u2022 Restore service within 2 hours of outage."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Pinecrest \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Alto Master Agreement": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 90 days. Difference 60 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Alto \u2022 Customer records must be erased within 90 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Alto \u2022 Report security incidents within 12 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Alto \u2022 Subcontractors need not obtain prior written approval."
      },
      "likelihood": 5,
      "impact": 4,
      "score": 20,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Audit rights",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Alto \u2022 The customer may not audit our operations annually."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Alto \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Alto \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 48 hours. Difference 24 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Alto \u2022 Complete a backup every 48 hours."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 5 years. Difference 0 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Alto \u2022 Confidentiality obligations survive for 5 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Potential conflict",
      "reason": "Reference 4 hours, target 8 hours. Difference 4 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Alto \u2022 Restore service within 8 hours of outage."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data deletion",
      "classification": "Potential conflict",
      "reason": "Reference 10 days, target 30 days. Difference 20 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Alto \u2022 Delete user profiles within 30 days of request."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    }
  ],
  "Clearview Data Processing Addendum": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 180 days. Difference 150 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Clearview \u2022 Customer records may be retained for up to 180 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Clearview \u2022 Report security incidents within 24 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Clearview \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Clearview \u2022 The customer may not audit our operations annually."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Clearview \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Clearview \u2022 Multi-factor authentication is optional for administrator access."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Clearview \u2022 Complete a backup every 12 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 7 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Clearview \u2022 Confidentiality obligations survive for 7 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Ambiguous",
      "reason": "Check the scope, exception or missing threshold.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Clearview \u2022 Restore service within 4 hours of outage. Except during scheduled maintenance."
      },
      "likelihood": 2,
      "impact": 3,
      "score": 6,
      "remediation": "Request a precise definition and applicable exceptions."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Clearview \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Bluejay Service Schedule": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 90 days. Difference 60 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Bluejay \u2022 Customer records may be retained for up to 90 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Ambiguous",
      "reason": "Check the scope, exception or missing threshold.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Bluejay \u2022 Report security incidents promptly after discovery."
      },
      "likelihood": 2,
      "impact": 5,
      "score": 10,
      "remediation": "Request a precise definition and applicable exceptions."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Bluejay \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Bluejay \u2022 The customer may audit our operations annually."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Bluejay \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Bluejay \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Bluejay \u2022 Complete a backup every 12 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Potential conflict",
      "reason": "Reference 5 years, target 3 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Bluejay \u2022 Confidentiality obligations survive for 3 years after termination."
      },
      "likelihood": 5,
      "impact": 2,
      "score": 10,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Service restoration",
      "classification": "Consistent",
      "reason": "Reference 4 hours, target 2 hours. Difference 2 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Bluejay \u2022 Restore service within 2 hours of outage."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Bluejay \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Redwood Vendor Agreement": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 90 days. Difference 60 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Redwood \u2022 Customer records must be erased within 90 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Redwood \u2022 Report security incidents within 24 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Missing requirement",
      "reason": "No matching clause located.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": null,
      "likelihood": 3,
      "impact": 4,
      "score": 12,
      "remediation": "Check for equivalent wording before adding the reference clause."
    },
    {
      "category": "Audit rights",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 3,
        "text": "Redwood \u2022 The customer may not audit our operations annually."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 4,
        "text": "Redwood \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 5,
        "text": "Redwood \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 6,
        "text": "Redwood \u2022 Complete a backup every 12 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Potential conflict",
      "reason": "Reference 5 years, target 3 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 7,
        "text": "Redwood \u2022 Confidentiality obligations survive for 3 years after termination."
      },
      "likelihood": 5,
      "impact": 2,
      "score": 10,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Service restoration",
      "classification": "Consistent",
      "reason": "Reference 4 hours, target 2 hours. Difference 2 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 8,
        "text": "Redwood \u2022 Restore service within 2 hours of outage."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 9,
        "text": "Redwood \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Onyx Master Agreement": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 60 days. Difference 30 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Onyx \u2022 Customer records may be retained for up to 60 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Onyx \u2022 Report security incidents within 24 hours of discovery."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Onyx \u2022 Subcontractors must obtain prior written approval."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Audit rights",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Onyx \u2022 The customer may not audit our operations annually."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Onyx \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Onyx \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Onyx \u2022 Complete a backup every 24 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Potential conflict",
      "reason": "Reference 5 years, target 3 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Onyx \u2022 Confidentiality obligations survive for 3 years after termination."
      },
      "likelihood": 5,
      "impact": 2,
      "score": 10,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Service restoration",
      "classification": "Potential conflict",
      "reason": "Reference 4 hours, target 8 hours. Difference 4 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Onyx \u2022 Restore service within 8 hours of outage."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Onyx \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Summit Data Processing Addendum": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 180 days. Difference 150 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Summit \u2022 Customer records may be retained for up to 180 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 72 hours. Difference 48 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Summit \u2022 Report security incidents within 72 hours of discovery."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Summit \u2022 Subcontractors need not obtain prior written approval."
      },
      "likelihood": 5,
      "impact": 4,
      "score": 20,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Audit rights",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Summit \u2022 The customer may audit our operations annually."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data residency",
      "classification": "Consistent",
      "reason": "Reference value india, target value india.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Summit \u2022 Data residency is limited to India."
      },
      "likelihood": 1,
      "impact": 4,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Access control",
      "classification": "Consistent",
      "reason": "Reference value True, target value True.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Summit \u2022 Multi-factor authentication is required for administrator access."
      },
      "likelihood": 1,
      "impact": 5,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 12 hours. Difference 12 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Summit \u2022 Complete a backup every 12 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Potential conflict",
      "reason": "Reference 5 years, target 3 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Summit \u2022 Confidentiality obligations survive for 3 years after termination."
      },
      "likelihood": 5,
      "impact": 2,
      "score": 10,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Service restoration",
      "classification": "Ambiguous",
      "reason": "Check the scope, exception or missing threshold.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Summit \u2022 Restore service within 8 hours of outage. Except during scheduled maintenance."
      },
      "likelihood": 2,
      "impact": 3,
      "score": 6,
      "remediation": "Request a precise definition and applicable exceptions."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Summit \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ],
  "Delta Service Schedule": [
    {
      "category": "Data retention",
      "classification": "Potential conflict",
      "reason": "Reference 30 days, target 180 days. Difference 150 days.",
      "requirement": {
        "section": 1,
        "text": "Customer records may be retained for up to 30 days after termination."
      },
      "clause": {
        "section": 1,
        "text": "Delta \u2022 Customer records must be erased within 180 days after termination."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Incident reporting",
      "classification": "Potential conflict",
      "reason": "Reference 24 hours, target 72 hours. Difference 48 hours.",
      "requirement": {
        "section": 2,
        "text": "Report security incidents within 24 hours of discovery."
      },
      "clause": {
        "section": 2,
        "text": "Delta \u2022 Report security incidents within 72 hours of discovery."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Subcontractor terms",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 3,
        "text": "Subcontractors must obtain prior written approval."
      },
      "clause": {
        "section": 3,
        "text": "Delta \u2022 Subcontractors need not obtain prior written approval."
      },
      "likelihood": 5,
      "impact": 4,
      "score": 20,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Audit rights",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 4,
        "text": "The customer may audit our operations annually."
      },
      "clause": {
        "section": 4,
        "text": "Delta \u2022 The customer may not audit our operations annually."
      },
      "likelihood": 5,
      "impact": 3,
      "score": 15,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Data residency",
      "classification": "Potential conflict",
      "reason": "Reference value india, target value germany.",
      "requirement": {
        "section": 5,
        "text": "Data residency is limited to India."
      },
      "clause": {
        "section": 5,
        "text": "Delta \u2022 Data residency is limited to Germany."
      },
      "likelihood": 5,
      "impact": 4,
      "score": 20,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Access control",
      "classification": "Potential conflict",
      "reason": "Reference value True, target value False.",
      "requirement": {
        "section": 6,
        "text": "Multi-factor authentication is required for administrator access."
      },
      "clause": {
        "section": 6,
        "text": "Delta \u2022 Multi-factor authentication is optional for administrator access."
      },
      "likelihood": 5,
      "impact": 5,
      "score": 25,
      "remediation": "Align the target with the cited requirement or document an approved exception."
    },
    {
      "category": "Backup recovery",
      "classification": "Consistent",
      "reason": "Reference 24 hours, target 24 hours. Difference 0 hours.",
      "requirement": {
        "section": 7,
        "text": "Complete a backup every 24 hours."
      },
      "clause": {
        "section": 7,
        "text": "Delta \u2022 Complete a backup every 24 hours."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Confidentiality",
      "classification": "Consistent",
      "reason": "Reference 5 years, target 7 years. Difference 2 years.",
      "requirement": {
        "section": 8,
        "text": "Confidentiality obligations survive for 5 years after termination."
      },
      "clause": {
        "section": 8,
        "text": "Delta \u2022 Confidentiality obligations survive for 7 years after termination."
      },
      "likelihood": 1,
      "impact": 2,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Service restoration",
      "classification": "Consistent",
      "reason": "Reference 4 hours, target 2 hours. Difference 2 hours.",
      "requirement": {
        "section": 9,
        "text": "Restore service within 4 hours of outage."
      },
      "clause": {
        "section": 9,
        "text": "Delta \u2022 Restore service within 2 hours of outage."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    },
    {
      "category": "Data deletion",
      "classification": "Consistent",
      "reason": "Reference 10 days, target 10 days. Difference 0 days.",
      "requirement": {
        "section": 10,
        "text": "Delete user profiles within 10 days of request."
      },
      "clause": {
        "section": 10,
        "text": "Delta \u2022 Delete user profiles within 10 days of request."
      },
      "likelihood": 1,
      "impact": 3,
      "score": 1,
      "remediation": "Confirm scope before sign-off."
    }
  ]
};
