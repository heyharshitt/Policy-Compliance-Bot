POLICY_CATEGORY_MAPPING = {

# -----------------------------
# GOVERN
# -----------------------------

"Information-Security-Policy.docx": "Govern",
"Identification-and-Authentication-Policy.docx": "Govern",
"Security-Assessment-and-Authorization-Policy.docx": "Govern",
"System-and-Services-Acquisition-Policy.docx": "Govern",
"Computer-Security-Threat-Response-Policy.docx": "Govern",
"Cyber-Incident-Response-Standard.docx": "Govern",
"Incident-Response-Policy.docx": "Govern",
"System-and-Communications-Protection-Policy.docx": "Govern",
"Information-Classification-Standard.docx": "Govern",
"Information-Security-Risk-Management-Standard.docx": "Govern",
"Risk-Assessment-Policy.docx": "Govern",
"Acceptable-Use-of-Information-Technology-Resources-Policy.docx": "Govern",
"Security-Awareness-and-Training-Policy.docx": "Govern",
"Personnel-Security-Policy.docx": "Govern",
"Physical-and-Environmental-Protection-Policy.docx": "Govern",

# -----------------------------
# IDENTIFY
# -----------------------------

"Access-Control-Policy.docx": "Identify",
"Account-Management-Access-Control-Standard.docx": "Identify",
"Configuration-Management-Policy.docx": "Identify",
"Sanitization-Secure-Disposal-Standard.docx": "Identify",
"Secure-Configuration-Standard.docx": "Identify",
"Secure-System-Development-Life-Cycle-Standard.docx": "Identify",
"Maintenance-Policy.docx": "Identify",
"Remote-Access-Standard.docx": "Identify",
"Security-Logging-Standard.docx": "Identify",
"Auditing-and-Accountability-Policy.docx": "Identify",
"System-and-Information-Integrity-Policy.docx": "Identify",
"Vulnerability-Scanning-Standard.docx": "Identify",
"Encryption-Standard.docx": "Identify",
"Media-Protection-Policy.docx": "Identify",
"Mobile-Device-Security.docx": "Identify",
"Patch-Management-Standard.docx": "Identify",
"Planning-Policy.docx": "Identify",

# -----------------------------
# PROTECT
# -----------------------------

"Authentication-Tokens-Standard.docx": "Protect",

# Many Protect policies overlap with Identify due to lifecycle controls
# so we will also treat some shared policies during retrieval.

# -----------------------------
# DETECT
# -----------------------------

# Detect relies mostly on monitoring and logging policies
# already mapped above but used via retrieval

# -----------------------------
# RESPOND
# -----------------------------

"Computer-Security-Threat-Response-Policy.docx": "Respond",
"Cyber-Incident-Response-Standard.docx": "Respond",
"Incident-Response-Policy.docx": "Respond",

# -----------------------------
# RECOVER
# -----------------------------

"Contingency-Planning-Policy.docx": "Recover",
}