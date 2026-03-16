CATEGORY_TO_FILES = {
    "Govern": [
        "Acceptable-Use-of-Information-Technology-Resources-Policy.docx",
        "Computer-Security-Threat-Response-Policy.docx",
        "Cyber-Incident-Response-Standard.docx",
        "Identification-and-Authentication-Policy.docx",
        "Incident-Response-Policy.docx",
        "Information-Classification-Standard.docx",
        "Information-Security-Policy.docx",
        "Information-Security-Risk-Management-Standard.docx",
        "Personnel-Security-Policy.docx",
        "Physical-and-Environmental-Protection-Policy.docx",
        "Risk-Assessment-Policy.docx",
        "Security-Assessment-and-Authorization-Policy.docx",
        "Security-Awareness-and-Training-Policy.docx",
        "System-and-Communications-Protection-Policy.docx",
        "System-and-Services-Acquisition-Policy.docx"
    ],
    "Identify": [
        "Acceptable-Use-of-Information-Technology-Resources-Policy.docx",
        "Access-Control-Policy.docx",
        "Account-Management-Access-Control-Standard.docx",
        "Auditing-and-Accountability-Policy.docx",
        "Computer-Security-Threat-Response-Policy.docx",
        "Configuration-Management-Policy.docx",
        "Contingency-Planning-Policy.docx",
        "Cyber-Incident-Response-Standard.docx",
        "Encryption-Standard.docx",
        "Identification-and-Authentication-Policy.docx",
        "Incident-Response-Policy.docx",
        "Information-Classification-Standard.docx",
        "Information-Security-Policy.docx",
        "Maintenance-Policy.docx",
        "Media-Protection-Policy.docx",
        "Mobile-Device-Security.docx",
        "Patch-Management-Standard.docx",
        "Planning-Policy.docx",
        "Remote-Access-Standard.docx",
        "Sanitization-Secure-Disposal-Standard.docx",
        "Secure-Configuration-Standard.docx",
        "Secure-System-Development-Life-Cycle-Standard.docx",
        "Security-Assessment-and-Authorization-Policy.docx",
        "Security-Logging-Standard.docx",
        "System-and-Communications-Protection-Policy.docx",
        "System-and-Information-Integrity-Policy.docx",
        "System-and-Services-Acquisition-Policy.docx",
        "Vulnerability-Scanning-Standard.docx"
    ],
    "Protect": [
        "Acceptable-Use-of-Information-Technology-Resources-Policy.docx",
        "Access-Control-Policy.docx",
        "Account-Management-Access-Control-Standard.docx",
        "Authentication-Tokens-Standard.docx",
        "Computer-Security-Threat-Response-Policy.docx",
        "Configuration-Management-Policy.docx",
        "Cyber-Incident-Response-Standard.docx",
        "Encryption-Standard.docx",
        "Identification-and-Authentication-Policy.docx",
        "Incident-Response-Policy.docx",
        "Information-Security-Policy.docx",
        "Maintenance-Policy.docx",
        "Media-Protection-Policy.docx",
        "Mobile-Device-Security.docx",
        "Patch-Management-Standard.docx",
        "Personnel-Security-Policy.docx",
        "Physical-and-Environmental-Protection-Policy.docx",
        "Remote-Access-Standard.docx",
        "Sanitization-Secure-Disposal-Standard.docx",
        "Secure-Configuration-Standard.docx",
        "Secure-System-Development-Life-Cycle-Standard.docx",
        "Security-Awareness-and-Training-Policy.docx",
        "System-and-Communications-Protection-Policy.docx",
        "System-and-Information-Integrity-Policy.docx"
    ],
    "Detect": [
        "Auditing-and-Accountability-Policy.docx",
        "Computer-Security-Threat-Response-Policy.docx",
        "Cyber-Incident-Response-Standard.docx",
        "Incident-Response-Policy.docx",
        "Information-Security-Policy.docx",
        "Maintenance-Policy.docx",
        "Security-Logging-Standard.docx",
        "System-and-Information-Integrity-Policy.docx",
        "Vulnerability-Scanning-Standard.docx"
    ],
    "Respond": [
        "Computer-Security-Threat-Response-Policy.docx",
        "Contingency-Planning-Policy.docx",
        "Cyber-Incident-Response-Standard.docx",
        "Incident-Response-Policy.docx"
    ],
    "Recover": [
        "Computer-Security-Threat-Response-Policy.docx",
        "Contingency-Planning-Policy.docx",
        "Cyber-Incident-Response-Standard.docx",
        "Incident-Response-Policy.docx"
    ]
}

FILE_TO_CATEGORIES = {}

for category, files in CATEGORY_TO_FILES.items():
    for file in files:
        FILE_TO_CATEGORIES.setdefault(file, []).append(category)


def get_files_for_category(category: str):
    return CATEGORY_TO_FILES.get(category, [])


def get_categories_for_file(file_name: str):
    return FILE_TO_CATEGORIES.get(file_name, [])


def get_all_categories():
    return list(CATEGORY_TO_FILES.keys())


def get_all_unique_files():
    return list(FILE_TO_CATEGORIES.keys())