import pandas as pd
import re

def load_rules(file_path):
    """Excel/CSV dosyasını temizleyerek ve hataları ayıklayarak yükler."""
    try:
        # Farklı kodlamaları sırasıyla dene
        try:
            df = pd.read_csv(file_path, encoding='utf-8')
        except:
            try:
                df = pd.read_csv(file_path, encoding='cp1254') # Türkçe/Windows desteği
            except:
                df = pd.read_csv(file_path, encoding='latin-1', on_bad_lines='skip')

        # 1. Sütun isimlerindeki gizli boşlukları temizle
        df.columns = df.columns.str.strip()

        # 2. Tamamen boş olan satırları uçur
        df = df.dropna(how='all')

        # 3. 'rule_id' veya 'pattern' sütunu boş olan satırları filtrele
        # Bu işlem senin o hayalet 81 kuralı gerçek sayısına indirir
        if 'rule_id' in df.columns:
            df = df[df['rule_id'].notna()]
        if 'pattern' in df.columns:
            df = df[df['pattern'].notna()]

        rules = df.to_dict('records')
        print(f"BAŞARILI: {len(rules)} gerçek kural yüklendi.")
        return rules
    except Exception as e:
        print(f"HATA: Kural dosyası işlenemedi: {e}")
        return []

def smart_analyze(line_content, rules_db):
    """Satırı kurallarla eşleştirir ve bulguları döner."""
    findings = []
    
    # Boş satırları veya sadece yorum olanları analiz etme (Performans için)
    stripped_line = line_content.strip()
    if not stripped_line or stripped_line.startswith(("//", "/*", "*")):
        return []

    for rule in rules_db:
        # Pattern verisini al ve string'e çevir
        pattern = str(rule.get('pattern', '')).strip()
        if not pattern or pattern == 'nan':
            continue

        try:
            # Regex ile satırda arama yap
            if re.search(pattern, line_content):
                findings.append({
                    "rule_id": str(rule.get('rule_id', 'MISRA-ID')),
                    "message": str(rule.get('message', 'Kural ihlali saptandı.')),
                    "severity": str(rule.get('severity', 'Warning'))
                })
        except re.error:
            # Hatalı regex formatı varsa pas geç
            continue
        except Exception:
            continue

    return findings