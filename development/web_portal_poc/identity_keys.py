"""Stable HMAC identity key shared by enrollment and read-only projection."""
import hashlib
import hmac
import re


def subject_key(subject, pepper):
    # Rotation requires migration; the raw Google subject is never persisted.
    if (not isinstance(subject, str) or not re.fullmatch(r'[0-9]{1,128}', subject)
            or not isinstance(pepper, bytes) or len(pepper) < 32):
        raise ValueError('invalid verified identity or key')
    return 'SUBJECT#' + hmac.new(pepper, subject.encode('ascii'), hashlib.sha256).hexdigest()


def email_key(email, pepper):
    if (not isinstance(email, str) or not email.isascii()
            or not re.fullmatch(r'[^@\s]{1,64}@jdu\.uz', email, re.I)
            or not isinstance(pepper, bytes) or len(pepper) < 32):
        raise ValueError('Invalid verified identity')
    return 'APPROVAL#' + hmac.new(pepper, b'email-v1\0' + email.casefold().encode('ascii'), hashlib.sha256).hexdigest()
