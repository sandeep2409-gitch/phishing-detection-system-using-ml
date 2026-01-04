import tldextract
from urllib.parse import urlparse
import re

def get_pro_features(url):
    parsed = urlparse(url)
    ext = tldextract.extract(url)
    hostname = ext.domain + "." + ext.suffix
    url_lower = url.lower()
    
    # 1. Defacement/Malicious Keyword Score
    deface_keywords = ['hacked', 'deface', 'pwned', 'shell', 'index.php', 'admin', 'bypass']
    deface_count = sum(1 for word in deface_keywords if word in url_lower)
    
    # 2. Extract core structural features
    features = [
        url.count('.'),                                     # NumDots
        len(ext.subdomain.split('.')) if ext.subdomain else 0, # SubdomainLevel
        len([s for s in parsed.path.split('/') if s]),      # PathLevel
        len(url),                                           # UrlLength
        url.count('-'),                                     # NumDash
        hostname.count('-'),                                # NumDashInHostname
        1 if "@" in url else 0,                             # AtSymbol
        1 if "~" in url else 0,                             # TildeSymbol
        url.count('_'),                                     # NumUnderscore
        url.count('%'),                                     # NumPercent
        len(parsed.query.split('&')) if parsed.query else 0,# NumQueryComponents
        url.count('&'),                                     # NumAmpersand
        url.count('#'),                                     # NumHash
        sum(c.isdigit() for c in url),                      # NumNumericChars
        1 if parsed.scheme != 'https' else 0,               # NoHttps
        deface_count,                                       # RandomString Score
        1 if re.match(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$", ext.domain) else 0, # IpAddress
        1 if ext.domain in ext.subdomain else 0,            # DomainInSubdomains
        1 if ext.domain in parsed.path else 0,              # DomainInPaths
        1 if 'https' in hostname else 0,                    # HttpsInHostname
        len(hostname),                                      # HostnameLength
        len(parsed.path),                                   # PathLength
        len(parsed.query),                                  # QueryLength
        1 if '//' in parsed.path else 0                     # DoubleSlashInPath
    ]
    
    # Pad to exactly 48 features (matches advanced dataset schema)
    while len(features) < 48:
        features.append(0)
        
    return features