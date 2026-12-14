"""Versioned deterministic verification rules across BlogHub vulnerability categories."""

from __future__ import annotations

RULE_VERSION = "1.0.0"

CWE_INDICATOR_RULES: dict[str, tuple[str, ...]] = {
    "CWE-89": ("sql", "syntax error", "sqlite", "select ", "union ", "quote", "ora-", "mysql"),
    "CWE-79": ("<script", "xss", "onerror", "javascript:", "unescaped", "innerhtml"),
    "CWE-1336": ("template", "jinja", "ssti", "{{", "}}", "render_template_string"),
    "CWE-639": ("idor", "object id", "user_id", "post_id", "another user", "unauthorized edit"),
    "CWE-284": ("admin", "forbidden", "access control", "role", "privilege", "403", "bypass"),
    "CWE-22": ("../", "..\\", "path traversal", "etc/passwd", "directory traversal", "filename="),
    "CWE-287": ("login", "password", "auth", "brute", "credential", "lockout", "weak hash"),
    "CWE-798": ("hardcoded", "secret_key", "api_key", "password=", "token=", "private key"),
    "CWE-693": ("content-security-policy", "x-frame-options", "hsts", "missing header", "nosniff"),
    "CWE-200": ("traceback", "debug", "stack trace", "disclosed", "sensitive", ".git", "version"),
    "CWE-352": ("csrf", "xsrf", "anti-forgery", "samesite", "missing token"),
    "CWE-918": ("ssrf", "127.0.0.1", "localhost", "metadata", "internal http", "fetch"),
}
